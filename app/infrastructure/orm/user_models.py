"""
사용자 관련 SQLAlchemy ORM 모델 모듈
TB_USER_SYNC 테이블에 대한 ORM 매핑을 정의합니다.
"""
from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm.base import Base


class UserORM(Base):
    """사용자 ORM 모델 (TB_USER_SYNC)"""

    __tablename__ = "TB_USER_SYNC"
    __table_args__ = {"comment": "사용자 동기화 테이블"}

    user_id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="사용자 ID")
    user_nm: Mapped[str] = mapped_column(String(200), nullable=False, comment="사용자명")
    email: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="이메일")
    dept_nm: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="부서명")
    emp_no: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="사번")
    ext_system_id: Mapped[str | None] = mapped_column(String(100), nullable=True, comment="외부 시스템 ID")
    sync_status: Mapped[str] = mapped_column(
        String(20), default="PENDING", server_default="PENDING", comment="동기화 상태 (PENDING/SUCCESS/FAIL)"
    )
    sync_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="동기화일시")
    use_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="사용 여부")
    reg_dt: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True, comment="등록일시"
    )
    upd_dt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="수정일시")
