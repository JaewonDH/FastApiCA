"""
권한 도메인 엔티티 모듈
TB_EXT_PERMISSION, TB_USER_EXT_PERMISSION 테이블에 대응하는
순수 Python 도메인 엔티티를 정의합니다.
"""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ExtPermission:
    """외부 권한 마스터 도메인 엔티티 (TB_EXT_PERMISSION)"""

    ext_permission_id: str                  # 외부 권한 ID (PK, UUID)
    permission_cd: str                      # 권한 코드 (UNIQUE)
    permission_nm: str                      # 권한명
    description: str | None = None         # 권한 설명
    use_yn: str = "Y"                       # 사용 여부 (Y/N)
    reg_dt: datetime | None = None          # 등록일시


@dataclass
class UserExtPermission:
    """사용자 외부 권한 도메인 엔티티 (TB_USER_EXT_PERMISSION)"""

    user_ext_permission_id: str             # 사용자 외부 권한 ID (PK, UUID)
    user_id: str                            # 사용자 ID (FK)
    ext_permission_id: str                  # 외부 권한 ID (FK)
    grant_yn: str = "N"                     # 권한 부여 여부 (Y/N)
    grant_dt: datetime | None = None        # 권한 부여일시
    expire_dt: datetime | None = None       # 만료일시
    sync_dt: datetime | None = None         # 동기화일시
    reg_dt: datetime | None = None          # 등록일시
    upd_dt: datetime | None = None          # 수정일시
