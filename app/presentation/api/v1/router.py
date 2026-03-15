"""
API v1 메인 라우터 모듈
각 도메인별 라우터를 하나의 API 라우터로 통합합니다.
"""
from fastapi import APIRouter

from app.presentation.api.v1.code.router import router as code_router
from app.presentation.api.v1.user.router import router as user_router
from app.presentation.api.v1.agent.router import router as agent_router
from app.presentation.api.v1.consent.router import router as consent_router
from app.presentation.api.v1.approval.router import router as approval_router
from app.presentation.api.v1.permission.router import router as permission_router

# v1 통합 라우터
api_router = APIRouter()

# 도메인별 라우터 등록
api_router.include_router(code_router, prefix="/codes", tags=["코드 관리"])
api_router.include_router(user_router, prefix="/users", tags=["사용자 관리"])
api_router.include_router(agent_router, prefix="/agents", tags=["에이전트 관리"])
api_router.include_router(consent_router, prefix="/consents", tags=["동의 관리"])
api_router.include_router(approval_router, prefix="/approvals", tags=["승인 관리"])
api_router.include_router(permission_router, prefix="/permissions", tags=["권한 관리"])
