"""
에이전트 애플리케이션 서비스 모듈
에이전트 등록/관리/구성원에 대한 비즈니스 로직을 구현합니다.

트랜잭션 전략:
  - create_agent: 여러 리포지토리를 하나의 트랜잭션으로 묶어야 하므로
    AbstractAgentUnitOfWork를 사용하여 서비스 레이어에서 직접 commit/rollback을 제어합니다.
  - 그 외 단순 조회·단건 수정: 리포지토리를 직접 사용하고,
    commit은 get_db()가 HTTP 요청 레벨에서 처리합니다.
"""
import uuid
from datetime import datetime

from app.core.exceptions import BusinessRuleError, DuplicateError, NotFoundError
from app.domain.agent.entities import Agent, AgentMember, AgentMemberRole, AgentStatus
from app.domain.agent.repositories import (
    AbstractAgentMemberRepository,
    AbstractAgentRepository,
)
from app.domain.agent.unit_of_work import AbstractAgentUnitOfWork
from app.domain.user.repositories import AbstractUserRepository


class AgentService:
    """에이전트 관리 서비스"""

    def __init__(
        self,
        uow: AbstractAgentUnitOfWork,
        agent_repo: AbstractAgentRepository,
        member_repo: AbstractAgentMemberRepository,
        user_repo: AbstractUserRepository,
    ):
        # create_agent 전용 Unit of Work (트랜잭션 경계 제어)
        self._uow = uow
        # 단순 조회·수정용 리포지토리 (get_db() 레벨 트랜잭션 사용)
        self._agent_repo = agent_repo
        self._member_repo = member_repo
        self._user_repo = user_repo

    # -------------------------------------------------------
    # 에이전트 관련 유즈케이스
    # -------------------------------------------------------
    def get_agents(
        self,
        status: AgentStatus | None = None,
        owner_user_id: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Agent], int]:
        """에이전트 목록을 조회합니다."""
        return self._agent_repo.find_all(
            status=status,
            owner_user_id=owner_user_id,
            del_yn="N",
            offset=offset,
            limit=limit,
        )

    def get_agent(self, agent_id: str) -> Agent:
        """에이전트 ID로 단건 조회합니다."""
        agent = self._agent_repo.find_by_id(agent_id)
        if not agent:
            raise NotFoundError("에이전트", agent_id)
        return agent

    def create_agent(
        self,
        agent_nm: str,
        owner_user_id: str,
        agent_desc: str | None = None,
        task_no: str | None = None,
        team_nm: str | None = None,
        charge_nm: str | None = None,
        group1_cd: str | None = None,
        group2_cd: str | None = None,
        reg_user_id: str | None = None,
    ) -> Agent:
        """
        에이전트를 신규 등록합니다. (신청 → PENDING 상태)

        트랜잭션 처리:
          Unit of Work 패턴을 사용하여 아래 두 작업을 하나의 트랜잭션으로 처리합니다.
            1. TB_AGENT INSERT
            2. TB_AGENT_MEMBER INSERT (소유자 자동 등록)
          중간에 예외가 발생하면 with 블록의 __exit__에서 자동으로 rollback됩니다.
          두 작업이 모두 성공해야만 명시적 commit()이 호출됩니다.
        """
        with self._uow:
            # 소유자 사용자 존재 여부 확인
            if not self._uow.user_repo.exists_by_id(owner_user_id):
                raise NotFoundError("사용자", owner_user_id)

            agent_id = str(uuid.uuid4())
            agent = Agent(
                agent_id=agent_id,
                agent_nm=agent_nm,
                agent_desc=agent_desc,
                task_no=task_no,
                team_nm=team_nm,
                charge_nm=charge_nm,
                group1_cd=group1_cd,
                group2_cd=group2_cd,
                agent_status_cd=AgentStatus.PENDING,
                owner_user_id=owner_user_id,
                del_yn="N",
                reg_user_id=reg_user_id or owner_user_id,
            )
            # 1단계: TB_AGENT INSERT (flush — 아직 미commit)
            saved_agent = self._uow.agent_repo.save(agent)

            # 2단계: TB_AGENT_MEMBER INSERT (flush — 아직 미commit)
            # 1단계가 성공해야 FK 제약 충족
            owner_member = AgentMember(
                agent_member_id=None,
                agent_id=agent_id,
                user_id=owner_user_id,
                role_cd=AgentMemberRole.AGENT_OWNER,
                use_yn="Y",
                reg_user_id=reg_user_id or owner_user_id,
            )
            self._uow.member_repo.save(owner_member)

            # 두 작업 모두 성공한 경우에만 commit
            self._uow.commit()

        return saved_agent

    def update_agent(
        self,
        agent_id: str,
        agent_nm: str,
        upd_user_id: str,
        agent_desc: str | None = None,
        task_no: str | None = None,
        team_nm: str | None = None,
        charge_nm: str | None = None,
        group1_cd: str | None = None,
        group2_cd: str | None = None,
    ) -> Agent:
        """에이전트 정보를 수정합니다."""
        agent = self._agent_repo.find_by_id(agent_id)
        if not agent:
            raise NotFoundError("에이전트", agent_id)

        # 삭제된 에이전트는 수정 불가
        if agent.del_yn == "Y":
            raise BusinessRuleError("삭제된 에이전트는 수정할 수 없습니다.")

        agent.agent_nm = agent_nm
        agent.agent_desc = agent_desc
        agent.task_no = task_no
        agent.team_nm = team_nm
        agent.charge_nm = charge_nm
        agent.group1_cd = group1_cd
        agent.group2_cd = group2_cd
        agent.upd_user_id = upd_user_id
        return self._agent_repo.update(agent)

    def request_delete_agent(self, agent_id: str, del_user_id: str) -> Agent:
        """에이전트 삭제를 요청합니다. (소프트 삭제 → DELETE_PENDING 상태)"""
        agent = self._agent_repo.find_by_id(agent_id)
        if not agent:
            raise NotFoundError("에이전트", agent_id)

        if agent.del_yn == "Y":
            raise BusinessRuleError("이미 삭제된 에이전트입니다.")

        if agent.agent_status_cd == AgentStatus.DELETE_PENDING:
            raise BusinessRuleError("이미 삭제 요청 중인 에이전트입니다.")

        agent.agent_status_cd = AgentStatus.DELETE_PENDING
        agent.upd_user_id = del_user_id
        return self._agent_repo.update(agent)

    # -------------------------------------------------------
    # 에이전트 구성원 관련 유즈케이스
    # -------------------------------------------------------
    def get_agent_members(self, agent_id: str) -> list[AgentMember]:
        """에이전트 구성원 목록을 조회합니다."""
        if not self._agent_repo.exists_by_id(agent_id):
            raise NotFoundError("에이전트", agent_id)
        return self._member_repo.find_all_by_agent(agent_id, use_yn="Y")

    def add_agent_member(
        self,
        agent_id: str,
        user_id: str,
        role_cd: AgentMemberRole,
        reg_user_id: str,
    ) -> AgentMember:
        """에이전트 구성원을 추가합니다."""
        if not self._agent_repo.exists_by_id(agent_id):
            raise NotFoundError("에이전트", agent_id)

        if not self._user_repo.exists_by_id(user_id):
            raise NotFoundError("사용자", user_id)

        # 이미 구성원인지 확인
        existing = self._member_repo.find_by_agent_and_user(agent_id, user_id)
        if existing:
            raise DuplicateError("에이전트 구성원", "user_id", user_id)

        member = AgentMember(
            agent_member_id=None,
            agent_id=agent_id,
            user_id=user_id,
            role_cd=role_cd,
            use_yn="Y",
            reg_user_id=reg_user_id,
        )
        return self._member_repo.save(member)

    def remove_agent_member(self, agent_id: str, member_id: int) -> None:
        """에이전트 구성원을 제거합니다. (소프트 삭제)"""
        if not self._agent_repo.exists_by_id(agent_id):
            raise NotFoundError("에이전트", agent_id)

        member = self._member_repo.find_by_id(member_id)
        if not member or member.agent_id != agent_id:
            raise NotFoundError("에이전트 구성원", member_id)

        # 소유자는 제거 불가
        if member.role_cd == AgentMemberRole.AGENT_OWNER:
            raise BusinessRuleError("에이전트 소유자는 구성원에서 제거할 수 없습니다.")

        self._member_repo.delete(member_id)
