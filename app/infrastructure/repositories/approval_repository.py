"""
승인 리포지토리 구현체 모듈
동기/비동기 구현체를 제공합니다.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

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
from app.infrastructure.orm.approval_models import AgentHistoryORM, ApprovalRequestORM


def _orm_to_approval(orm: ApprovalRequestORM) -> ApprovalRequest:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return ApprovalRequest(
        approval_req_id=orm.approval_req_id,
        agent_id=orm.agent_id,
        req_type_cd=ApprovalReqType(orm.req_type_cd),
        req_status_cd=ApprovalReqStatus(orm.req_status_cd),
        req_user_id=orm.req_user_id,
        req_dt=orm.req_dt,
        process_user_id=orm.process_user_id,
        process_dt=orm.process_dt,
        reject_reason=orm.reject_reason,
        reg_dt=orm.reg_dt,
    )


def _orm_to_history(orm: AgentHistoryORM) -> AgentHistory:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return AgentHistory(
        history_id=orm.history_id,
        agent_id=orm.agent_id,
        change_type_cd=AgentHistoryChangeType(orm.change_type_cd),
        reg_user_id=orm.reg_user_id,
        before_status_cd=orm.before_status_cd,
        after_status_cd=orm.after_status_cd,
        before_agent_nm=orm.before_agent_nm,
        after_agent_nm=orm.after_agent_nm,
        before_agent_desc=orm.before_agent_desc,
        after_agent_desc=orm.after_agent_desc,
        approval_req_id=orm.approval_req_id,
        reg_dt=orm.reg_dt,
    )


# -------------------------------------------------------
# 동기 구현체
# -------------------------------------------------------
class SyncApprovalRequestRepository(AbstractApprovalRequestRepository):
    """승인 요청 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all(
        self,
        req_type_cd: ApprovalReqType | None = None,
        req_status_cd: ApprovalReqStatus | None = None,
        agent_id: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[ApprovalRequest], int]:
        """승인 요청 목록을 조회합니다."""
        stmt = select(ApprovalRequestORM)
        if req_type_cd is not None:
            stmt = stmt.where(ApprovalRequestORM.req_type_cd == req_type_cd.value)
        if req_status_cd is not None:
            stmt = stmt.where(ApprovalRequestORM.req_status_cd == req_status_cd.value)
        if agent_id is not None:
            stmt = stmt.where(ApprovalRequestORM.agent_id == agent_id)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self._session.execute(count_stmt).scalar() or 0

        stmt = stmt.order_by(ApprovalRequestORM.reg_dt.desc()).offset(offset).limit(limit)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_approval(r) for r in result], total

    def find_by_id(self, approval_req_id: int) -> ApprovalRequest | None:
        """승인 요청 ID로 단건 조회합니다."""
        orm = self._session.get(ApprovalRequestORM, approval_req_id)
        return _orm_to_approval(orm) if orm else None

    def find_pending_by_agent(self, agent_id: str) -> ApprovalRequest | None:
        """에이전트 ID로 대기 중인 승인 요청을 조회합니다."""
        stmt = select(ApprovalRequestORM).where(
            ApprovalRequestORM.agent_id == agent_id,
            ApprovalRequestORM.req_status_cd == ApprovalReqStatus.PENDING.value,
        )
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_approval(orm) if orm else None

    def save(self, approval: ApprovalRequest) -> ApprovalRequest:
        """승인 요청을 저장합니다."""
        now = datetime.now()
        orm = ApprovalRequestORM(
            agent_id=approval.agent_id,
            req_type_cd=approval.req_type_cd.value,
            req_status_cd=approval.req_status_cd.value,
            req_user_id=approval.req_user_id,
            req_dt=now,
            reg_dt=now,
        )
        self._session.add(orm)
        self._session.flush()
        approval.approval_req_id = orm.approval_req_id
        approval.req_dt = now
        approval.reg_dt = now
        return approval

    def update(self, approval: ApprovalRequest) -> ApprovalRequest:
        """승인 요청 정보를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(ApprovalRequestORM, approval.approval_req_id)
        if orm:
            orm.req_status_cd = approval.req_status_cd.value
            orm.process_user_id = approval.process_user_id
            orm.process_dt = now
            orm.reject_reason = approval.reject_reason
            self._session.flush()
        approval.process_dt = now
        return approval


class SyncAgentHistoryRepository(AbstractAgentHistoryRepository):
    """에이전트 이력 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all_by_agent(self, agent_id: str) -> list[AgentHistory]:
        """에이전트 ID로 이력 목록을 조회합니다."""
        stmt = (
            select(AgentHistoryORM)
            .where(AgentHistoryORM.agent_id == agent_id)
            .order_by(AgentHistoryORM.reg_dt.desc())
        )
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_history(r) for r in result]

    def save(self, history: AgentHistory) -> AgentHistory:
        """에이전트 이력을 저장합니다."""
        now = datetime.now()
        orm = AgentHistoryORM(
            agent_id=history.agent_id,
            change_type_cd=history.change_type_cd.value,
            before_status_cd=history.before_status_cd,
            after_status_cd=history.after_status_cd,
            before_agent_nm=history.before_agent_nm,
            after_agent_nm=history.after_agent_nm,
            before_agent_desc=history.before_agent_desc,
            after_agent_desc=history.after_agent_desc,
            approval_req_id=history.approval_req_id,
            reg_dt=now,
            reg_user_id=history.reg_user_id,
        )
        self._session.add(orm)
        self._session.flush()
        history.history_id = orm.history_id
        history.reg_dt = now
        return history
