"""
코드 API Pydantic 스키마 모듈
코드 그룹/상세 API의 요청 및 응답 스키마를 정의합니다.
"""
from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


# -------------------------------------------------------
# 공통 응답 모델
# -------------------------------------------------------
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
# 코드 그룹 스키마
# -------------------------------------------------------
class CodeGroupCreateRequest(BaseModel):
    """코드 그룹 등록 요청 스키마"""
    group_cd: str = Field(..., max_length=50, description="코드 그룹 코드")
    group_nm: str = Field(..., max_length=200, description="코드 그룹명")
    group_desc: str | None = Field(None, max_length=1000, description="코드 그룹 설명")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")
    reg_user_id: str = Field(..., max_length=50, description="등록자 ID")


class CodeGroupUpdateRequest(BaseModel):
    """코드 그룹 수정 요청 스키마"""
    group_nm: str = Field(..., max_length=200, description="코드 그룹명")
    group_desc: str | None = Field(None, max_length=1000, description="코드 그룹 설명")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")
    upd_user_id: str = Field(..., max_length=50, description="수정자 ID")


class CodeGroupResponse(BaseModel):
    """코드 그룹 응답 스키마"""
    group_cd: str
    group_nm: str
    group_desc: str | None = None
    use_yn: str
    reg_dt: datetime | None = None
    reg_user_id: str | None = None
    upd_dt: datetime | None = None
    upd_user_id: str | None = None

    model_config = {"from_attributes": True}


# -------------------------------------------------------
# 코드 상세 스키마
# -------------------------------------------------------
class CodeDetailCreateRequest(BaseModel):
    """코드 상세 등록 요청 스키마"""
    code_val: str = Field(..., max_length=100, description="코드 값")
    code_nm: str = Field(..., max_length=200, description="코드명")
    code_desc: str | None = Field(None, max_length=1000, description="코드 설명")
    sort_order: int = Field(0, ge=0, description="정렬 순서")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")
    reg_user_id: str = Field(..., max_length=50, description="등록자 ID")


class CodeDetailUpdateRequest(BaseModel):
    """코드 상세 수정 요청 스키마"""
    code_nm: str = Field(..., max_length=200, description="코드명")
    code_desc: str | None = Field(None, max_length=1000, description="코드 설명")
    sort_order: int = Field(0, ge=0, description="정렬 순서")
    use_yn: str = Field("Y", pattern="^[YN]$", description="사용 여부 (Y/N)")
    upd_user_id: str = Field(..., max_length=50, description="수정자 ID")


class CodeDetailResponse(BaseModel):
    """코드 상세 응답 스키마"""
    group_cd: str
    code_val: str
    code_nm: str
    code_desc: str | None = None
    sort_order: int
    use_yn: str
    reg_dt: datetime | None = None
    reg_user_id: str | None = None
    upd_dt: datetime | None = None
    upd_user_id: str | None = None

    model_config = {"from_attributes": True}
