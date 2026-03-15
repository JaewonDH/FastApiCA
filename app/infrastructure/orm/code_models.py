"""
코드 관련 SQLAlchemy ORM 모델 모듈
TB_CODE_GROUP, TB_CODE_DETAIL 테이블에 대한 ORM 매핑을 정의합니다.
"""
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.orm.base import AuditMixin, Base


class CodeGroupORM(AuditMixin, Base):
    """코드 그룹 ORM 모델 (TB_CODE_GROUP)"""

    __tablename__ = "TB_CODE_GROUP"
    __table_args__ = {"comment": "코드 그룹 테이블"}

    group_cd: Mapped[str] = mapped_column(
        String(50), primary_key=True, comment="코드 그룹 코드"
    )
    group_nm: Mapped[str] = mapped_column(String(200), nullable=False, comment="코드 그룹명")
    group_desc: Mapped[str | None] = mapped_column(String(1000), nullable=True, comment="코드 그룹 설명")
    use_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="사용 여부")

    # 관계: 코드 상세 목록 (1:N)
    details: Mapped[list["CodeDetailORM"]] = relationship(
        "CodeDetailORM",
        back_populates="group",
        cascade="all, delete-orphan",
        lazy="select",
    )


class CodeDetailORM(AuditMixin, Base):
    """코드 상세 ORM 모델 (TB_CODE_DETAIL)"""

    __tablename__ = "TB_CODE_DETAIL"
    __table_args__ = {"comment": "코드 상세 테이블"}

    group_cd: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("TB_CODE_GROUP.group_cd"),
        primary_key=True,
        comment="코드 그룹 코드",
    )
    code_val: Mapped[str] = mapped_column(String(100), primary_key=True, comment="코드 값")
    code_nm: Mapped[str] = mapped_column(String(200), nullable=False, comment="코드명")
    code_desc: Mapped[str | None] = mapped_column(String(1000), nullable=True, comment="코드 설명")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0", comment="정렬 순서")
    use_yn: Mapped[str] = mapped_column(String(1), default="Y", server_default="Y", comment="사용 여부")

    # 관계: 코드 그룹 (N:1)
    group: Mapped["CodeGroupORM"] = relationship(
        "CodeGroupORM",
        back_populates="details",
        lazy="select",
    )
