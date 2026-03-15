"""
에이전트 리포지토리 구현체 모듈
동기/비동기 구현체를 제공합니다.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.domain.agent.entities import (
    Agent,
    AgentMember,
    AgentMemberRole,
    AgentStatus,
    AgentSystemAccess,
    AgentAccessSyncStatus,
)
from app.domain.agent.repositories import (
    AbstractAgentMemberRepository,
    AbstractAgentRepository,
    AbstractAgentSystemAccessRepository,
)
from app.infrastructure.orm.agent_models import AgentMemberORM, AgentORM, AgentSystemAccessORM


def _orm_to_agent(orm: AgentORM) -> Agent:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return Agent(
        agent_id=orm.agent_id,
        agent_nm=orm.agent_nm,
        agent_desc=orm.agent_desc,
        task_no=orm.task_no,
        team_nm=orm.team_nm,
        charge_nm=orm.charge_nm,
        group1_cd=orm.group1_cd,
        group2_cd=orm.group2_cd,
        agent_status_cd=AgentStatus(orm.agent_status_cd),
        owner_user_id=orm.owner_user_id,
        del_yn=orm.del_yn,
        del_dt=orm.del_dt,
        del_user_id=orm.del_user_id,
        reg_dt=orm.reg_dt,
        upd_dt=orm.upd_dt,
        reg_user_id=orm.reg_user_id,
        upd_user_id=orm.upd_user_id,
    )


def _orm_to_member(orm: AgentMemberORM) -> AgentMember:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return AgentMember(
        agent_member_id=orm.agent_member_id,
        agent_id=orm.agent_id,
        user_id=orm.user_id,
        role_cd=AgentMemberRole(orm.role_cd),
        use_yn=orm.use_yn,
        reg_dt=orm.reg_dt,
        upd_dt=orm.upd_dt,
        reg_user_id=orm.reg_user_id,
        upd_user_id=orm.upd_user_id,
    )


def _orm_to_access(orm: AgentSystemAccessORM) -> AgentSystemAccess:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return AgentSystemAccess(
        access_id=orm.access_id,
        user_id=orm.user_id,
        grant_yn=orm.grant_yn,
        grant_reason=orm.grant_reason,
        grant_dt=orm.grant_dt,
        expire_dt=orm.expire_dt,
        sync_dt=orm.sync_dt,
        sync_status=AgentAccessSyncStatus(orm.sync_status),
        reg_dt=orm.reg_dt,
        upd_dt=orm.upd_dt,
    )


# -------------------------------------------------------
# 동기 구현체
# -------------------------------------------------------
class SyncAgentRepository(AbstractAgentRepository):
    """에이전트 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all(
        self,
        status: AgentStatus | None = None,
        owner_user_id: str | None = None,
        del_yn: str = "N",
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Agent], int]:
        """에이전트 목록을 조회합니다."""
        stmt = select(AgentORM).where(AgentORM.del_yn == del_yn)
        if status is not None:
            stmt = stmt.where(AgentORM.agent_status_cd == status.value)
        if owner_user_id is not None:
            stmt = stmt.where(AgentORM.owner_user_id == owner_user_id)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self._session.execute(count_stmt).scalar() or 0

        stmt = stmt.order_by(AgentORM.reg_dt.desc()).offset(offset).limit(limit)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_agent(r) for r in result], total

    def find_by_id(self, agent_id: str) -> Agent | None:
        """에이전트 ID로 단건 조회합니다."""
        orm = self._session.get(AgentORM, agent_id)
        return _orm_to_agent(orm) if orm else None

    def save(self, agent: Agent) -> Agent:
        """에이전트를 저장합니다."""
        now = datetime.now()
        orm = AgentORM(
            agent_id=agent.agent_id,
            agent_nm=agent.agent_nm,
            agent_desc=agent.agent_desc,
            task_no=agent.task_no,
            team_nm=agent.team_nm,
            charge_nm=agent.charge_nm,
            group1_cd=agent.group1_cd,
            group2_cd=agent.group2_cd,
            agent_status_cd=agent.agent_status_cd.value,
            owner_user_id=agent.owner_user_id,
            del_yn=agent.del_yn,
            reg_dt=now,
            reg_user_id=agent.reg_user_id,
        )
        self._session.add(orm)
        self._session.flush()
        agent.reg_dt = now
        return agent

    def update(self, agent: Agent) -> Agent:
        """에이전트 정보를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(AgentORM, agent.agent_id)
        if orm:
            orm.agent_nm = agent.agent_nm
            orm.agent_desc = agent.agent_desc
            orm.task_no = agent.task_no
            orm.team_nm = agent.team_nm
            orm.charge_nm = agent.charge_nm
            orm.group1_cd = agent.group1_cd
            orm.group2_cd = agent.group2_cd
            orm.agent_status_cd = agent.agent_status_cd.value
            orm.del_yn = agent.del_yn
            orm.del_dt = agent.del_dt
            orm.del_user_id = agent.del_user_id
            orm.upd_dt = now
            orm.upd_user_id = agent.upd_user_id
            self._session.flush()
        agent.upd_dt = now
        return agent

    def exists_by_id(self, agent_id: str) -> bool:
        """에이전트 ID 존재 여부를 확인합니다."""
        stmt = select(func.count()).where(AgentORM.agent_id == agent_id)
        count = self._session.execute(stmt).scalar()
        return (count or 0) > 0


class SyncAgentMemberRepository(AbstractAgentMemberRepository):
    """에이전트 구성원 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all_by_agent(self, agent_id: str, use_yn: str | None = None) -> list[AgentMember]:
        """에이전트 ID로 구성원 목록을 조회합니다."""
        stmt = select(AgentMemberORM).where(AgentMemberORM.agent_id == agent_id)
        if use_yn is not None:
            stmt = stmt.where(AgentMemberORM.use_yn == use_yn)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_member(r) for r in result]

    def find_by_id(self, agent_member_id: int) -> AgentMember | None:
        """구성원 ID로 단건 조회합니다."""
        orm = self._session.get(AgentMemberORM, agent_member_id)
        return _orm_to_member(orm) if orm else None

    def find_by_agent_and_user(self, agent_id: str, user_id: str) -> AgentMember | None:
        """에이전트 ID와 사용자 ID로 구성원을 조회합니다."""
        stmt = select(AgentMemberORM).where(
            AgentMemberORM.agent_id == agent_id,
            AgentMemberORM.user_id == user_id,
            AgentMemberORM.use_yn == "Y",
        )
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_member(orm) if orm else None

    def save(self, member: AgentMember) -> AgentMember:
        """에이전트 구성원을 저장합니다."""
        now = datetime.now()
        orm = AgentMemberORM(
            agent_id=member.agent_id,
            user_id=member.user_id,
            role_cd=member.role_cd.value,
            use_yn=member.use_yn,
            reg_dt=now,
            reg_user_id=member.reg_user_id,
        )
        self._session.add(orm)
        self._session.flush()
        member.agent_member_id = orm.agent_member_id
        member.reg_dt = now
        return member

    def update(self, member: AgentMember) -> AgentMember:
        """에이전트 구성원 정보를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(AgentMemberORM, member.agent_member_id)
        if orm:
            orm.role_cd = member.role_cd.value
            orm.use_yn = member.use_yn
            orm.upd_dt = now
            orm.upd_user_id = member.upd_user_id
            self._session.flush()
        member.upd_dt = now
        return member

    def delete(self, agent_member_id: int) -> None:
        """에이전트 구성원을 소프트 삭제합니다."""
        now = datetime.now()
        orm = self._session.get(AgentMemberORM, agent_member_id)
        if orm:
            orm.use_yn = "N"
            orm.upd_dt = now
            self._session.flush()


class SyncAgentSystemAccessRepository(AbstractAgentSystemAccessRepository):
    """에이전트 시스템 접근 권한 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_by_user_id(self, user_id: str) -> AgentSystemAccess | None:
        """사용자 ID로 시스템 접근 권한을 조회합니다."""
        stmt = select(AgentSystemAccessORM).where(AgentSystemAccessORM.user_id == user_id)
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_access(orm) if orm else None

    def save(self, access: AgentSystemAccess) -> AgentSystemAccess:
        """시스템 접근 권한을 저장합니다."""
        now = datetime.now()
        orm = AgentSystemAccessORM(
            user_id=access.user_id,
            grant_yn=access.grant_yn,
            grant_reason=access.grant_reason,
            grant_dt=access.grant_dt,
            expire_dt=access.expire_dt,
            sync_status=access.sync_status.value,
            reg_dt=now,
        )
        self._session.add(orm)
        self._session.flush()
        access.access_id = orm.access_id
        access.reg_dt = now
        return access

    def update(self, access: AgentSystemAccess) -> AgentSystemAccess:
        """시스템 접근 권한을 수정합니다."""
        now = datetime.now()
        orm = self._session.get(AgentSystemAccessORM, access.access_id)
        if orm:
            orm.grant_yn = access.grant_yn
            orm.grant_reason = access.grant_reason
            orm.grant_dt = access.grant_dt
            orm.expire_dt = access.expire_dt
            orm.sync_dt = access.sync_dt
            orm.sync_status = access.sync_status.value
            orm.upd_dt = now
            self._session.flush()
        access.upd_dt = now
        return access
