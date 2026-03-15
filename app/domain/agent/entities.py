"""
에이전트 도메인 엔티티 모듈
TB_AGENT, TB_AGENT_MEMBER, TB_AGENT_SYSTEM_ACCESS 테이블에 대응하는
순수 Python 도메인 엔티티를 정의합니다.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class AgentStatus(str, Enum):
    """에이전트 상태 열거형"""
    PENDING = "PENDING"                   # 승인 대기
    REJECTED = "REJECTED"                 # 반려
    DEV = "DEV"                           # 개발 중
    OPEN = "OPEN"                         # 운영 중
    DELETE_PENDING = "DELETE_PENDING"     # 삭제 대기


class AgentMemberRole(str, Enum):
    """에이전트 구성원 역할 열거형"""
    AGENT_OWNER = "AGENT_OWNER"           # 에이전트 소유자
    AGENT_DEV = "AGENT_DEV"              # 에이전트 개발자


class AgentAccessSyncStatus(str, Enum):
    """에이전트 시스템 접근 동기화 상태 열거형"""
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAIL = "FAIL"


@dataclass
class Agent:
    """에이전트 도메인 엔티티 (TB_AGENT)"""

    agent_id: str                                       # 에이전트 ID (PK, UUID)
    agent_nm: str                                       # 에이전트명
    owner_user_id: str                                  # 소유자 사용자 ID (FK)
    agent_desc: str | None = None                       # 에이전트 설명
    task_no: str | None = None                          # 과제번호
    team_nm: str | None = None                          # 팀명
    charge_nm: str | None = None                        # 담당자명
    group1_cd: str | None = None                        # 그룹1 코드
    group2_cd: str | None = None                        # 그룹2 코드
    agent_status_cd: AgentStatus = AgentStatus.PENDING  # 에이전트 상태
    del_yn: str = "N"                                   # 삭제 여부 (Y/N)
    del_dt: datetime | None = None                      # 삭제일시
    del_user_id: str | None = None                      # 삭제자 ID
    reg_dt: datetime | None = None                      # 등록일시
    upd_dt: datetime | None = None                      # 수정일시
    reg_user_id: str | None = None                      # 등록자 ID
    upd_user_id: str | None = None                      # 수정자 ID
    members: list["AgentMember"] = field(default_factory=list)  # 구성원 목록


@dataclass
class AgentMember:
    """에이전트 구성원 도메인 엔티티 (TB_AGENT_MEMBER)"""

    agent_member_id: int | None                         # 구성원 ID (PK, Sequence)
    agent_id: str                                       # 에이전트 ID (FK)
    user_id: str                                        # 사용자 ID (FK)
    role_cd: AgentMemberRole = AgentMemberRole.AGENT_DEV  # 역할 코드
    use_yn: str = "Y"                                   # 사용 여부 (Y/N)
    reg_dt: datetime | None = None                      # 등록일시
    upd_dt: datetime | None = None                      # 수정일시
    reg_user_id: str | None = None                      # 등록자 ID
    upd_user_id: str | None = None                      # 수정자 ID


@dataclass
class AgentSystemAccess:
    """에이전트 시스템 접근 권한 도메인 엔티티 (TB_AGENT_SYSTEM_ACCESS)"""

    access_id: int | None                               # 접근 권한 ID (PK, Sequence)
    user_id: str                                        # 사용자 ID (FK)
    grant_yn: str = "N"                                 # 승인 여부 (Y/N)
    grant_reason: str | None = None                     # 승인 사유
    grant_dt: datetime | None = None                    # 승인일시
    expire_dt: datetime | None = None                   # 만료일시
    sync_dt: datetime | None = None                     # 동기화일시
    sync_status: AgentAccessSyncStatus = AgentAccessSyncStatus.PENDING  # 동기화 상태
    reg_dt: datetime | None = None                      # 등록일시
    upd_dt: datetime | None = None                      # 수정일시
