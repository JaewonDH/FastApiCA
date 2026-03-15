"""
에이전트 API Pydantic 스키마 모듈
에이전트 관리 API의 요청 및 응답 스키마를 정의합니다.
"""
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from app.domain.agent.entities import AgentMemberRole, AgentStatus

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
# 에이전트 스키마
# -------------------------------------------------------
class AgentCreateRequest(BaseModel):
    """에이전트 등록 요청 스키마"""
    agent_nm: str = Field(..., max_length=200, description="에이전트명")
    owner_user_id: str = Field(..., max_length=50, description="소유자 사용자 ID")
    agent_desc: str | None = Field(None, max_length=2000, description="에이전트 설명")
    task_no: str | None = Field(None, max_length=100, description="과제번호")
    team_nm: str | None = Field(None, max_length=200, description="팀명")
    charge_nm: str | None = Field(None, max_length=200, description="담당자명")
    group1_cd: str | None = Field(None, max_length=50, description="그룹1 코드")
    group2_cd: str | None = Field(None, max_length=50, description="그룹2 코드")
    reg_user_id: str | None = Field(None, max_length=50, description="등록자 ID")


class AgentUpdateRequest(BaseModel):
    """에이전트 수정 요청 스키마"""
    agent_nm: str = Field(..., max_length=200, description="에이전트명")
    upd_user_id: str = Field(..., max_length=50, description="수정자 ID")
    agent_desc: str | None = Field(None, max_length=2000, description="에이전트 설명")
    task_no: str | None = Field(None, max_length=100, description="과제번호")
    team_nm: str | None = Field(None, max_length=200, description="팀명")
    charge_nm: str | None = Field(None, max_length=200, description="담당자명")
    group1_cd: str | None = Field(None, max_length=50, description="그룹1 코드")
    group2_cd: str | None = Field(None, max_length=50, description="그룹2 코드")


class AgentDeleteRequest(BaseModel):
    """에이전트 삭제 요청 스키마"""
    del_user_id: str = Field(..., max_length=50, description="삭제 요청자 ID")


class AgentResponse(BaseModel):
    """에이전트 응답 스키마"""
    agent_id: str
    agent_nm: str
    agent_desc: str | None = None
    task_no: str | None = None
    team_nm: str | None = None
    charge_nm: str | None = None
    group1_cd: str | None = None
    group2_cd: str | None = None
    agent_status_cd: AgentStatus
    owner_user_id: str
    del_yn: str
    del_dt: datetime | None = None
    del_user_id: str | None = None
    reg_dt: datetime | None = None
    upd_dt: datetime | None = None
    reg_user_id: str | None = None
    upd_user_id: str | None = None

    model_config = {"from_attributes": True}


# -------------------------------------------------------
# 에이전트 구성원 스키마
# -------------------------------------------------------
class AgentMemberAddRequest(BaseModel):
    """에이전트 구성원 추가 요청 스키마"""
    user_id: str = Field(..., max_length=50, description="사용자 ID")
    role_cd: AgentMemberRole = Field(AgentMemberRole.AGENT_DEV, description="역할 코드")
    reg_user_id: str = Field(..., max_length=50, description="등록자 ID")


class AgentMemberResponse(BaseModel):
    """에이전트 구성원 응답 스키마"""
    agent_member_id: int | None = None
    agent_id: str
    user_id: str
    role_cd: AgentMemberRole
    use_yn: str
    reg_dt: datetime | None = None
    upd_dt: datetime | None = None
    reg_user_id: str | None = None
    upd_user_id: str | None = None

    model_config = {"from_attributes": True}
