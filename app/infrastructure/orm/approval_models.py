"""
승인 관련 SQLAlchemy ORM 모델 모듈
TB_APPROVAL_REQUEST, TB_AGENT_HISTORY 테이블에 대한 ORM 매핑을 정의합니다.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Sequence, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm.base import Base

# Oracle Sequence 정의
seq_approval_req_id = Sequence("SEQ_APPROVAL_REQ_ID", metadata=Base.metadata)
seq_history_id = Sequence("SEQ_HISTORY_ID", metadata=Base.metadata)


class ApprovalRequestORM(Base):
    """승인 요청 ORM 모델 (TB_APPROVAL_REQUEST)"""

    __tablename__ = "TB_APPROVAL_REQUEST"
    __table_args__ = {"comment": "승인 요청 테이블"}

    approval_req_id: Mapped[int] = mapped_column(
        Integer,
        seq_approval_req_id,
        primary_key=True,
        server_default=seq_approval_req_id.next_value(),
        comment="승인 요청 ID (Sequence)",
    )
    agent_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_AGENT.agent_id"), nullable=False, comment="에이전트 ID"
    )
    req_type_cd: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="요청 유형 (CREATE/DELETE)"
    )
    req_status_cd: Mapped[str] = mapped_column(
        String(20), default="PENDING", server_default="PENDING",
        comment="요청 상태 (PENDING/APPROVED/REJECTED)"
    )
    req_user_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=False, comment="요청자 사용자 ID"
    )
    req_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="요청일시")
    process_user_id: Mapped[str | None] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=True, comment="처리자 사용자 ID"
    )
    process_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="처리일시")
    reject_reason: Mapped[str | None] = mapped_column(String(1000), nullable=True, comment="반려 사유")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")


class AgentHistoryORM(Base):
    """에이전트 이력 ORM 모델 (TB_AGENT_HISTORY)"""

    __tablename__ = "TB_AGENT_HISTORY"
    __table_args__ = {"comment": "에이전트 이력 테이블"}

    history_id: Mapped[int] = mapped_column(
        Integer,
        seq_history_id,
        primary_key=True,
        server_default=seq_history_id.next_value(),
        comment="이력 ID (Sequence)",
    )
    agent_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_AGENT.agent_id"), nullable=False, comment="에이전트 ID"
    )
    change_type_cd: Mapped[str] = mapped_column(
        String(20), nullable=False,
        comment="변경 유형 (CREATE/UPDATE/STATUS_CHANGE/DELETE_REQ/DELETE)"
    )
    before_status_cd: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="변경 전 상태")
    after_status_cd: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="변경 후 상태")
    before_agent_nm: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="변경 전 에이전트명")
    after_agent_nm: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="변경 후 에이전트명")
    before_agent_desc: Mapped[str | None] = mapped_column(String(2000), nullable=True, comment="변경 전 에이전트 설명")
    after_agent_desc: Mapped[str | None] = mapped_column(String(2000), nullable=True, comment="변경 후 에이전트 설명")
    approval_req_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("TB_APPROVAL_REQUEST.approval_req_id"), nullable=True, comment="승인 요청 ID"
    )
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")
    reg_user_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="등록자 사용자 ID")
