"""
승인 도메인 엔티티 모듈
TB_APPROVAL_REQUEST, TB_AGENT_HISTORY 테이블에 대응하는
순수 Python 도메인 엔티티를 정의합니다.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ApprovalReqType(str, Enum):
    """승인 요청 유형 열거형"""
    CREATE = "CREATE"   # 신규 등록 요청
    DELETE = "DELETE"   # 삭제 요청


class ApprovalReqStatus(str, Enum):
    """승인 요청 상태 열거형"""
    PENDING = "PENDING"     # 승인 대기
    APPROVED = "APPROVED"   # 승인 완료
    REJECTED = "REJECTED"   # 반려


class AgentHistoryChangeType(str, Enum):
    """에이전트 이력 변경 유형 열거형"""
    CREATE = "CREATE"               # 에이전트 생성
    UPDATE = "UPDATE"               # 에이전트 수정
    STATUS_CHANGE = "STATUS_CHANGE" # 상태 변경
    DELETE_REQ = "DELETE_REQ"       # 삭제 요청
    DELETE = "DELETE"               # 삭제 완료


@dataclass
class ApprovalRequest:
    """승인 요청 도메인 엔티티 (TB_APPROVAL_REQUEST)"""

    approval_req_id: int | None                         # 승인 요청 ID (PK, Sequence)
    agent_id: str                                       # 에이전트 ID (FK)
    req_type_cd: ApprovalReqType                        # 요청 유형 (CREATE/DELETE)
    req_user_id: str                                    # 요청자 사용자 ID (FK)
    req_status_cd: ApprovalReqStatus = ApprovalReqStatus.PENDING  # 요청 상태
    req_dt: datetime | None = None                      # 요청일시
    process_user_id: str | None = None                  # 처리자 사용자 ID (FK, nullable)
    process_dt: datetime | None = None                  # 처리일시
    reject_reason: str | None = None                    # 반려 사유
    reg_dt: datetime | None = None                      # 등록일시


@dataclass
class AgentHistory:
    """에이전트 이력 도메인 엔티티 (TB_AGENT_HISTORY)"""

    history_id: int | None                              # 이력 ID (PK, Sequence)
    agent_id: str                                       # 에이전트 ID (FK)
    change_type_cd: AgentHistoryChangeType              # 변경 유형
    reg_user_id: str                                    # 등록자 사용자 ID
    before_status_cd: str | None = None                 # 변경 전 상태
    after_status_cd: str | None = None                  # 변경 후 상태
    before_agent_nm: str | None = None                  # 변경 전 에이전트명
    after_agent_nm: str | None = None                   # 변경 후 에이전트명
    before_agent_desc: str | None = None                # 변경 전 에이전트 설명
    after_agent_desc: str | None = None                 # 변경 후 에이전트 설명
    approval_req_id: int | None = None                  # 승인 요청 ID (FK, nullable)
    reg_dt: datetime | None = None                      # 등록일시
