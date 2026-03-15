"""
동의 도메인 엔티티 모듈
TB_CONSENT_ITEM, TB_AGENT_CONSENT, TB_AGENT_CONSENT_VALUE 테이블에 대응하는
순수 Python 도메인 엔티티를 정의합니다.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ConsentItemType(str, Enum):
    """동의 항목 유형 열거형"""
    YN = "YN"       # 예/아니오 선택형
    TEXT = "TEXT"   # 텍스트 입력형


@dataclass
class ConsentItem:
    """동의 항목 도메인 엔티티 (TB_CONSENT_ITEM)"""

    consent_item_id: str                            # 동의 항목 ID (PK, UUID)
    item_nm: str                                    # 항목명
    item_desc: str | None = None                    # 항목 설명
    sort_order: int = 0                             # 정렬 순서
    item_type_cd: ConsentItemType = ConsentItemType.YN  # 항목 유형
    required_yn: str = "Y"                          # 필수 여부 (Y/N)
    use_yn: str = "Y"                               # 사용 여부 (Y/N)
    reg_dt: datetime | None = None                  # 등록일시


@dataclass
class AgentConsent:
    """에이전트 동의 도메인 엔티티 (TB_AGENT_CONSENT)"""

    agent_consent_id: str                           # 에이전트 동의 ID (PK, UUID)
    agent_id: str                                   # 에이전트 ID (FK)
    consent_item_id: str                            # 동의 항목 ID (FK)
    user_id: str                                    # 사용자 ID (FK)
    agree_yn: str | None = None                     # 동의 여부 (Y/N, nullable)
    agree_dt: datetime | None = None                # 동의 일시
    values: list["AgentConsentValue"] = field(default_factory=list)  # 텍스트 입력값 목록


@dataclass
class AgentConsentValue:
    """에이전트 동의 텍스트 값 도메인 엔티티 (TB_AGENT_CONSENT_VALUE)"""

    consent_value_id: str                           # 동의 값 ID (PK, UUID)
    agent_consent_id: str                           # 에이전트 동의 ID (FK)
    text_value: str | None = None                   # 텍스트 값
    sort_order: int = 0                             # 정렬 순서
    reg_dt: datetime | None = None                  # 등록일시
