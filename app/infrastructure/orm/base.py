"""
SQLAlchemy ORM 기본 설정 모듈
DeclarativeBase 및 공통 컬럼 믹스인을 정의합니다.
"""
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """SQLAlchemy ORM 모델의 기본 DeclarativeBase 클래스"""
    pass


class TimestampMixin:
    """등록일시/수정일시 공통 컬럼 믹스인"""

    reg_dt: Mapped[datetime | None] = mapped_column(
        DateTime,
        default=func.sysdate(),
        server_default=func.sysdate(),
        comment="등록일시",
    )
    upd_dt: Mapped[datetime | None] = mapped_column(
        DateTime,
        onupdate=func.sysdate(),
        nullable=True,
        comment="수정일시",
    )


class AuditMixin(TimestampMixin):
    """등록/수정 사용자 및 일시 공통 컬럼 믹스인"""

    reg_user_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        comment="등록자 ID",
    )
    upd_user_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        comment="수정자 ID",
    )
