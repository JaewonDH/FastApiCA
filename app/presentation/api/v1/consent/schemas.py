"""
동의 API Pydantic 스키마 모듈
동의 항목 및 에이전트 동의 처리 API의 요청 및 응답 스키마를 정의합니다.
"""
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from app.domain.consent.entities import ConsentItemType

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """API 공통 응답 모델"""
    success: bool = True
    data: T | None = None
    message: str = "요청이 성공적으로 처리되었습니다."


# -------------------------------------------------------
# 동의 항목 스키마
# -------------------------------------------------------
class ConsentItemCreateRequest(BaseModel):
    """동의 항목 등록 요청 스키마"""
    item_nm: str = Field(..., max_length=200, description="항목명")
    item_desc: str | None = Field(None, max_length=2000, description="항목 설명")
    sort_order: int = Field(0, ge=0, description="정렬 순서")
    item_type_cd: ConsentItemType = Field(ConsentItemType.YN, description="항목 유형 (YN/TEXT)")
    required_yn: str = Field("Y", pattern="^[YN]$", description="필수 여부 (Y/N)")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")


class ConsentItemResponse(BaseModel):
    """동의 항목 응답 스키마"""
    consent_item_id: str
    item_nm: str
    item_desc: str | None = None
    sort_order: int
    item_type_cd: ConsentItemType
    required_yn: str
    use_yn: str
    reg_dt: datetime | None = None

    model_config = {"from_attributes": True}


# -------------------------------------------------------
# 에이전트 동의 스키마
# -------------------------------------------------------
class AgentConsentRequest(BaseModel):
    """에이전트 동의 처리 요청 스키마"""
    consent_item_id: str = Field(..., description="동의 항목 ID")
    user_id: str = Field(..., max_length=50, description="처리 사용자 ID")
    agree_yn: str | None = Field(None, pattern="^[YN]$", description="동의 여부 (YN 유형일 때)")
    text_values: list[str] | None = Field(None, description="텍스트 입력값 목록 (TEXT 유형일 때)")


class AgentConsentValueResponse(BaseModel):
    """에이전트 동의 텍스트 값 응답 스키마"""
    consent_value_id: str
    agent_consent_id: str
    text_value: str | None = None
    sort_order: int
    reg_dt: datetime | None = None

    model_config = {"from_attributes": True}


class AgentConsentResponse(BaseModel):
    """에이전트 동의 응답 스키마"""
    agent_consent_id: str
    agent_id: str
    consent_item_id: str
    user_id: str
    agree_yn: str | None = None
    agree_dt: datetime | None = None
    values: list[AgentConsentValueResponse] = []

    model_config = {"from_attributes": True}
