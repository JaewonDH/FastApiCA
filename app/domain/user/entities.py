"""
사용자 도메인 엔티티 모듈
TB_USER_SYNC 테이블에 대응하는 순수 Python 도메인 엔티티를 정의합니다.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class SyncStatus(str, Enum):
    """사용자 동기화 상태 열거형"""
    PENDING = "PENDING"     # 동기화 대기
    SUCCESS = "SUCCESS"     # 동기화 성공
    FAIL = "FAIL"           # 동기화 실패


@dataclass
class User:
    """사용자 도메인 엔티티 (TB_USER_SYNC)"""

    user_id: str                            # 사용자 ID (PK)
    user_nm: str                            # 사용자명
    email: str | None = None               # 이메일
    dept_nm: str | None = None             # 부서명
    emp_no: str | None = None              # 사번
    ext_system_id: str | None = None       # 외부 시스템 ID
    sync_status: SyncStatus = SyncStatus.PENDING  # 동기화 상태
    sync_dt: datetime | None = None        # 동기화 일시
    use_yn: str = "Y"                      # 사용 여부 (Y/N)
    reg_dt: datetime | None = None         # 등록일시
    upd_dt: datetime | None = None         # 수정일시
