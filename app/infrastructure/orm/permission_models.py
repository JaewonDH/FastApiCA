"""
권한 관련 SQLAlchemy ORM 모델 모듈
TB_EXT_PERMISSION, TB_USER_EXT_PERMISSION 테이블에 대한 ORM 매핑을 정의합니다.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm.base import Base


class ExtPermissionORM(Base):
    """외부 권한 마스터 ORM 모델 (TB_EXT_PERMISSION)"""

    __tablename__ = "TB_EXT_PERMISSION"
    __table_args__ = {"comment": "외부 권한 마스터 테이블"}

    ext_permission_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, comment="외부 권한 ID (UUID)"
    )
    permission_cd: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True, comment="권한 코드 (UNIQUE)"
    )
    permission_nm: Mapped[str] = mapped_column(String(200), nullable=False, comment="권한명")
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True, comment="권한 설명")
    use_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="사용 여부")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")


class UserExtPermissionORM(Base):
    """사용자 외부 권한 ORM 모델 (TB_USER_EXT_PERMISSION)"""

    __tablename__ = "TB_USER_EXT_PERMISSION"
    __table_args__ = {"comment": "사용자 외부 권한 테이블"}

    user_ext_permission_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, comment="사용자 외부 권한 ID (UUID)"
    )
    user_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("TB_USER_SYNC.user_id"), nullable=False, comment="사용자 ID"
    )
    ext_permission_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("TB_EXT_PERMISSION.ext_permission_id"), nullable=False, comment="외부 권한 ID"
    )
    grant_yn: Mapped[str] = mapped_column(String(1), default="N", server_default="N", comment="권한 부여 여부")
    grant_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="권한 부여일시")
    expire_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="만료일시")
    sync_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="동기화일시")
    reg_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="등록일시")
    upd_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="수정일시")
