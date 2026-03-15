"""
승인 애플리케이션 서비스 모듈
에이전트 등록/삭제 승인 처리에 대한 비즈니스 로직을 구현합니다.
"""
from datetime import datetime

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.domain.agent.entities import AgentStatus
from app.domain.agent.repositories import AbstractAgentRepository
from app.domain.approval.entities import (
    AgentHistory,
    AgentHistoryChangeType,
    ApprovalRequest,
    ApprovalReqStatus,
    ApprovalReqType,
)
from app.domain.approval.repositories import (
    AbstractAgentHistoryRepository,
    AbstractApprovalRequestRepository,
)


class ApprovalService:
    """승인 관리 서비스"""

    def __init__(
        self,
        approval_repo: AbstractApprovalRequestRepository,
        history_repo: AbstractAgentHistoryRepository,
        agent_repo: AbstractAgentRepository,
    ):
        self._approval_repo = approval_repo
        self._history_repo = history_repo
        self._agent_repo = agent_repo

    def get_approvals(
        self,
        req_type_cd: ApprovalReqType | None = None,
        req_status_cd: ApprovalReqStatus | None = None,
        agent_id: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[ApprovalRequest], int]:
        """승인 요청 목록을 조회합니다."""
        return self._approval_repo.find_all(
            req_type_cd=req_type_cd,
            req_status_cd=req_status_cd,
            agent_id=agent_id,
            offset=offset,
            limit=limit,
        )

    def get_approval(self, approval_req_id: int) -> ApprovalRequest:
        """승인 요청 ID로 단건 조회합니다."""
        approval = self._approval_repo.find_by_id(approval_req_id)
        if not approval:
            raise NotFoundError("승인 요청", approval_req_id)
        return approval

    def approve(self, approval_req_id: int, process_user_id: str) -> ApprovalRequest:
        """승인을 처리합니다."""
        approval = self._approval_repo.find_by_id(approval_req_id)
        if not approval:
            raise NotFoundError("승인 요청", approval_req_id)

        # 이미 처리된 요청 검사
        if approval.req_status_cd != ApprovalReqStatus.PENDING:
            raise BusinessRuleError(
                f"이미 처리된 승인 요청입니다. (현재 상태: {approval.req_status_cd.value})"
            )

        # 에이전트 조회
        agent = self._agent_repo.find_by_id(approval.agent_id)
        if not agent:
            raise NotFoundError("에이전트", approval.agent_id)

        before_status = agent.agent_status_cd

        # 승인 유형에 따라 에이전트 상태 변경
        if approval.req_type_cd == ApprovalReqType.CREATE:
            agent.agent_status_cd = AgentStatus.DEV
        elif approval.req_type_cd == ApprovalReqType.DELETE:
            agent.agent_status_cd = AgentStatus.OPEN  # 삭제 요청 취소가 아닌 실제 삭제
            agent.del_yn = "Y"
            agent.del_dt = datetime.now()
            agent.del_user_id = process_user_id

        agent.upd_user_id = process_user_id
        self._agent_repo.update(agent)

        # 승인 요청 상태 갱신
        approval.req_status_cd = ApprovalReqStatus.APPROVED
        approval.process_user_id = process_user_id
        updated_approval = self._approval_repo.update(approval)

        # 에이전트 이력 기록
        history = AgentHistory(
            history_id=None,
            agent_id=agent.agent_id,
            change_type_cd=AgentHistoryChangeType.STATUS_CHANGE,
            reg_user_id=process_user_id,
            before_status_cd=before_status.value,
            after_status_cd=agent.agent_status_cd.value,
            approval_req_id=approval_req_id,
        )
        self._history_repo.save(history)

        return updated_approval

    def reject(
        self, approval_req_id: int, process_user_id: str, reject_reason: str
    ) -> ApprovalRequest:
        """승인을 반려합니다."""
        approval = self._approval_repo.find_by_id(approval_req_id)
        if not approval:
            raise NotFoundError("승인 요청", approval_req_id)

        if approval.req_status_cd != ApprovalReqStatus.PENDING:
            raise BusinessRuleError(
                f"이미 처리된 승인 요청입니다. (현재 상태: {approval.req_status_cd.value})"
            )

        if not reject_reason or not reject_reason.strip():
            raise BusinessRuleError("반려 사유는 필수입니다.")

        # 에이전트 조회
        agent = self._agent_repo.find_by_id(approval.agent_id)
        if not agent:
            raise NotFoundError("에이전트", approval.agent_id)

        before_status = agent.agent_status_cd

        # 에이전트 상태를 REJECTED로 변경
        agent.agent_status_cd = AgentStatus.REJECTED
        agent.upd_user_id = process_user_id
        self._agent_repo.update(agent)

        # 승인 요청 상태 갱신
        approval.req_status_cd = ApprovalReqStatus.REJECTED
        approval.process_user_id = process_user_id
        approval.reject_reason = reject_reason
        updated_approval = self._approval_repo.update(approval)

        # 에이전트 이력 기록
        history = AgentHistory(
            history_id=None,
            agent_id=agent.agent_id,
            change_type_cd=AgentHistoryChangeType.STATUS_CHANGE,
            reg_user_id=process_user_id,
            before_status_cd=before_status.value,
            after_status_cd=AgentStatus.REJECTED.value,
            approval_req_id=approval_req_id,
        )
        self._history_repo.save(history)

        return updated_approval
