"""
에이전트 관련 SQLAlchemy ORM 모델 모듈
TB_AGENT, TB_AGENT_MEMBER, TB_AGENT_SYSTEM_ACCESS 테이블에 대한 ORM 매핑을 정의합니다.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Sequence, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.orm.base import Base

# Oracle Sequence 정의
seq_access_id = Sequence("SEQ_ACCESS_ID", metadata=Base.metadata)
seq_agent_member_id = Sequence("SEQ_AGENT_MEMBER_ID", metadata=Base.metadata)


class AgentORM(Base):
    """에이전트 ORM 모델 (TB_AGENT)"""

    __tablename__ = "TB_AGENT"
    __table_args__ = {"comment": "에이전트 테이블"}

    agent_id: Mapped[str] = mapped_column(String(36), primary_key=True, comment="에이전트 ID (UUID)")
    agent_nm: Mapped[str] = mapped_column(String(200), nullable=False, comment="에이전트명")
    agent_desc: Mapped[str | None] = mapped_column(String(2000), nullable=True, comment="에이전트 설명")
    task_no: Mapped[str | None] = mapped_column(String(100), nullable=True, comment="과제번호")
    team_nm: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="팀명")
    charge_nm: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="담당자명")
    group1_cd: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="그룹1 코드")
    group2_cd: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="그룹2 코드")
    agent_status_cd: Mapped[str] = mapped_column(
        String(20), default="PENDING", server_default="PENDING",
        comment="에이전트 상태 (PENDING/REJECTED/DEV/OPEN/DELETE_PENDING)"
    )
    owner_user_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=False, comment="소유자 사용자 ID"
    )
    del_yn: Mapped[str] = mapped_column(String(1), default="N", server_default="N", comment="삭제 여부")
    del_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="삭제일시")
    del_user_id: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="삭제자 ID")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")
    upd_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="수정일시")
    reg_user_id: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="등록자 ID")
    upd_user_id: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="수정자 ID")

    # 관계: 구성원 목록 (1:N)
    members: Mapped[list["AgentMemberORM"]] = relationship(
        "AgentMemberORM",
        back_populates="agent",
        lazy="select",
    )


class AgentMemberORM(Base):
    """에이전트 구성원 ORM 모델 (TB_AGENT_MEMBER)"""

    __tablename__ = "TB_AGENT_MEMBER"
    __table_args__ = {"comment": "에이전트 구성원 테이블"}

    agent_member_id: Mapped[int] = mapped_column(
        Integer,
        seq_agent_member_id,
        primary_key=True,
        server_default=seq_agent_member_id.next_value(),
        comment="구성원 ID (Sequence)",
    )
    agent_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_AGENT.agent_id"), nullable=False, comment="에이전트 ID"
    )
    user_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=False, comment="사용자 ID"
    )
    role_cd: Mapped[str] = mapped_column(
        String(20), default="AGENT_DEV", server_default="AGENT_DEV",
        comment="역할 코드 (AGENT_OWNER/AGENT_DEV)"
    )
    use_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="사용 여부")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")
    upd_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="수정일시")
    reg_user_id: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="등록자 ID")
    upd_user_id: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="수정자 ID")

    # 관계: 에이전트 (N:1)
    agent: Mapped["AgentORM"] = relationship(
        "AgentORM",
        back_populates="members",
        lazy="select",
    )


class AgentSystemAccessORM(Base):
    """에이전트 시스템 접근 권한 ORM 모델 (TB_AGENT_SYSTEM_ACCESS)"""

    __tablename__ = "TB_AGENT_SYSTEM_ACCESS"
    __table_args__ = {"comment": "에이전트 시스템 접근 권한 테이블"}

    access_id: Mapped[int] = mapped_column(
        Integer,
        seq_access_id,
        primary_key=True,
        server_default=seq_access_id.next_value(),
        comment="접근 권한 ID (Sequence)",
    )
    user_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=False, comment="사용자 ID"
    )
    grant_yn: Mapped[str] = mapped_column(String(1), default="N", server_default="N", comment="승인 여부")
    grant_reason: Mapped[str | None] = mapped_column(String(1000), nullable=True, comment="승인 사유")
    grant_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="승인일시")
    expire_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="만료일시")
    sync_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="동기화일시")
    sync_status: Mapped[str] = mapped_column(
        String(20), default="PENDING", server_default="PENDING", comment="동기화 상태"
    )
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")
    upd_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="수정일시")
