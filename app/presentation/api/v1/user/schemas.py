"""
사용자 API Pydantic 스키마 모듈
사용자 관리 API의 요청 및 응답 스키마를 정의합니다.
"""
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, EmailStr, Field

from app.domain.user.entities import SyncStatus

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
# 사용자 스키마
# -------------------------------------------------------
class UserSyncRequest(BaseModel):
    """사용자 동기화 요청 스키마"""
    user_id: str = Field(..., max_length=50, description="사용자 ID")
    user_nm: str = Field(..., max_length=200, description="사용자명")
    email: str | None = Field(None, max_length=200, description="이메일")
    dept_nm: str | None = Field(None, max_length=200, description="부서명")
    emp_no: str | None = Field(None, max_length=50, description="사번")
    ext_system_id: str | None = Field(None, max_length=100, description="외부 시스템 ID")


class UserUpdateRequest(BaseModel):
    """사용자 수정 요청 스키마"""
    user_nm: str = Field(..., max_length=200, description="사용자명")
    email: str | None = Field(None, max_length=200, description="이메일")
    dept_nm: str | None = Field(None, max_length=200, description="부서명")
    emp_no: str | None = Field(None, max_length=50, description="사번")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")


class UserResponse(BaseModel):
    """사용자 응답 스키마"""
    user_id: str
    user_nm: str
    email: str | None = None
    dept_nm: str | None = None
    emp_no: str | None = None
    ext_system_id: str | None = None
    sync_status: SyncStatus
    sync_dt: datetime | None = None
    use_yn: str
    reg_dt: datetime | None = None
    upd_dt: datetime | None = None

    model_config = {"from_attributes": True}
