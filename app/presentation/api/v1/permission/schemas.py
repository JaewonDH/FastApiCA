"""
권한 API Pydantic 스키마 모듈
외부 권한 마스터 및 사용자 권한 관리 API의 요청 및 응답 스키마를 정의합니다.
"""
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """API 공통 응답 모델"""
    success: bool = True
    data: T | None = None
    message: str = "요청이 성공적으로 처리되었습니다."


# -------------------------------------------------------
# 외부 권한 마스터 스키마
# -------------------------------------------------------
class ExtPermissionCreateRequest(BaseModel):
    """외부 권한 마스터 등록 요청 스키마"""
    permission_cd: str = Field(..., max_length=100, description="권한 코드 (UNIQUE)")
    permission_nm: str = Field(..., max_length=200, description="권한명")
    description: str | None = Field(None, max_length=2000, description="권한 설명")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")


class ExtPermissionResponse(BaseModel):
    """외부 권한 마스터 응답 스키마"""
    ext_permission_id: str
    permission_cd: str
    permission_nm: str
    description: str | None = None
    use_yn: str
    reg_dt: datetime | None = None

    model_config = {"from_attributes": True}


# -------------------------------------------------------
# 사용자 외부 권한 스키마
# -------------------------------------------------------
class UserPermissionGrantRequest(BaseModel):
    """사용자 외부 권한 부여 요청 스키마"""
    ext_permission_id: str = Field(..., description="외부 권한 ID")
    expire_dt: datetime | None = Field(None, description="만료일시 (None이면 무기한)")


class UserExtPermissionResponse(BaseModel):
    """사용자 외부 권한 응답 스키마"""
    user_ext_permission_id: str
    user_id: str
    ext_permission_id: str
    grant_yn: str
    grant_dt: datetime | None = None
    expire_dt: datetime | None = None
    sync_dt: datetime | None = None
    reg_dt: datetime | None = None
    upd_dt: datetime | None = None

    model_config = {"from_attributes": True}
