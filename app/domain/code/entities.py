"""
코드 도메인 엔티티 모듈
TB_CODE_GROUP, TB_CODE_DETAIL 테이블에 대응하는 순수 Python 도메인 엔티티를 정의합니다.
SQLAlchemy 의존성 없이 dataclass로 구현합니다.
"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CodeGroup:
    """코드 그룹 도메인 엔티티 (TB_CODE_GROUP)"""

    group_cd: str                           # 코드 그룹 코드 (PK)
    group_nm: str                           # 코드 그룹명
    group_desc: str | None = None           # 코드 그룹 설명
    use_yn: str = "Y"                       # 사용 여부 (Y/N)
    reg_dt: datetime | None = None          # 등록일시
    reg_user_id: str | None = None          # 등록자 ID
    upd_dt: datetime | None = None          # 수정일시
    upd_user_id: str | None = None          # 수정자 ID
    details: list["CodeDetail"] = field(default_factory=list)  # 하위 코드 목록


@dataclass
class CodeDetail:
    """코드 상세 도메인 엔티티 (TB_CODE_DETAIL)"""

    group_cd: str                           # 코드 그룹 코드 (PK, FK)
    code_val: str                           # 코드 값 (PK)
    code_nm: str                            # 코드명
    code_desc: str | None = None            # 코드 설명
    sort_order: int = 0                     # 정렬 순서
    use_yn: str = "Y"                       # 사용 여부 (Y/N)
    reg_dt: datetime | None = None          # 등록일시
    reg_user_id: str | None = None          # 등록자 ID
    upd_dt: datetime | None = None          # 수정일시
    upd_user_id: str | None = None          # 수정자 ID
