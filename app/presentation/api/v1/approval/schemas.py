"""
승인 API Pydantic 스키마 모듈
승인 요청 관리 API의 요청 및 응답 스키마를 정의합니다.
"""
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from app.domain.approval.entities import ApprovalReqStatus, ApprovalReqType

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """API 공통 응답 모델"""
    success: bool = True
    data: T | None = None
    message: str = "요청이 성공적으로 처리되었습니다."


class PaginatedResponse(BaseModel, Generic[T]):
    """페이징 응답 모델"""
    success: bool = True
    data: list[T] = []
    total: int = 0
    offset: int = 0
    limit: int = 20
    message: str = "요청이 성공적으로 처리되었습니다."


# -------------------------------------------------------
# 승인 요청 스키마
# -------------------------------------------------------
class ApprovalProcessRequest(BaseModel):
    """승인 처리 요청 스키마"""
    process_user_id: str = Field(..., max_length=50, description="처리자 사용자 ID")


class ApprovalRejectRequest(BaseModel):
    """반려 처리 요청 스키마"""
    process_user_id: str = Field(..., max_length=50, description="처리자 사용자 ID")
    reject_reason: str = Field(..., max_length=1000, description="반려 사유")


class ApprovalResponse(BaseModel):
    """승인 요청 응답 스키마"""
    approval_req_id: int | None = None
    agent_id: str
    req_type_cd: ApprovalReqType
    req_status_cd: ApprovalReqStatus
    req_user_id: str
    req_dt: datetime | None = None
    process_user_id: str | None = None
    process_dt: datetime | None = None
    reject_reason: str | None = None
    reg_dt: datetime | None = None

    model_config = {"from_attributes": True}
