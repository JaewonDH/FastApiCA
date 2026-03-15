"""
동의 관련 SQLAlchemy ORM 모델 모듈
TB_CONSENT_ITEM, TB_AGENT_CONSENT, TB_AGENT_CONSENT_VALUE 테이블에 대한 ORM 매핑을 정의합니다.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.orm.base import Base


class ConsentItemORM(Base):
    """동의 항목 ORM 모델 (TB_CONSENT_ITEM)"""

    __tablename__ = "TB_CONSENT_ITEM"
    __table_args__ = {"comment": "동의 항목 마스터 테이블"}

    consent_item_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, comment="동의 항목 ID (UUID)"
    )
    item_nm: Mapped[str] = mapped_column(String(200), nullable=False, comment="항목명")
    item_desc: Mapped[str | None] = mapped_column(String(2000), nullable=True, comment="항목 설명")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0", comment="정렬 순서")
    item_type_cd: Mapped[str] = mapped_column(
        String(10), default="YN", server_default="YN", comment="항목 유형 (YN/TEXT)"
    )
    required_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="필수 여부")
    use_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="사용 여부")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")


class AgentConsentORM(Base):
    """에이전트 동의 ORM 모델 (TB_AGENT_CONSENT)"""

    __tablename__ = "TB_AGENT_CONSENT"
    __table_args__ = {"comment": "에이전트 동의 테이블"}

    agent_consent_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, comment="에이전트 동의 ID (UUID)"
    )
    agent_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_AGENT.agent_id"), nullable=False, comment="에이전트 ID"
    )
    consent_item_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_CONSENT_ITEM.consent_item_id"), nullable=False, comment="동의 항목 ID"
    )
    agree_yn: Mapped[str | None] = mapped_column(String(1), nullable=True, comment="동의 여부 (Y/N)")
    agree_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="동의일시")
    user_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=False, comment="사용자 ID"
    )

    # 관계: 동의 텍스트 값 목록 (1:N)
    values: Mapped[list["AgentConsentValueORM"]] = relationship(
        "AgentConsentValueORM",
        back_populates="consent",
        cascade="all, delete-orphan",
        lazy="select",
    )


class AgentConsentValueORM(Base):
    """에이전트 동의 텍스트 값 ORM 모델 (TB_AGENT_CONSENT_VALUE)"""

    __tablename__ = "TB_AGENT_CONSENT_VALUE"
    __table_args__ = {"comment": "에이전트 동의 텍스트 값 테이블"}

    consent_value_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, comment="동의 값 ID (UUID)"
    )
    agent_consent_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_AGENT_CONSENT.agent_consent_id"), nullable=False, comment="에이전트 동의 ID"
    )
    text_value: Mapped[str | None] = mapped_column(String(4000), nullable=True, comment="텍스트 값")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0", comment="정렬 순서")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")

    # 관계: 에이전트 동의 (N:1)
    consent: Mapped["AgentConsentORM"] = relationship(
        "AgentConsentORM",
        back_populates="values",
        lazy="select",
    )
