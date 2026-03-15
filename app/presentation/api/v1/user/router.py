"""
사용자 API 라우터 모듈
사용자 관리 엔드포인트를 제공합니다.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.application.user.services import UserService
from app.core.database import get_db
from app.domain.user.entities import SyncStatus
from app.infrastructure.repositories.user_repository import SyncUserRepository
from app.presentation.api.v1.user.schemas import (
    PaginatedResponse,
    ResponseModel,
    UserResponse,
    UserSyncRequest,
    UserUpdateRequest,
)

router = APIRouter()


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """사용자 서비스 의존성 팩토리 함수"""
    return UserService(user_repo=SyncUserRepository(db))


@router.get("/", response_model=PaginatedResponse[UserResponse], summary="사용자 목록 조회")
def get_users(
    use_yn: str | None = Query(None, description="사용 여부 필터 (Y/N)"),
    sync_status: SyncStatus | None = Query(None, description="동기화 상태 필터"),
    offset: int = Query(0, ge=0, description="조회 시작 위치"),
    limit: int = Query(20, ge=1, le=100, description="조회 건수"),
    service: UserService = Depends(get_user_service),
):
    """사용자 목록을 조회합니다."""
    users, total = service.get_users(
        use_yn=use_yn,
        sync_status=sync_status,
        offset=offset,
        limit=limit,
    )
    data = [UserResponse(**u.__dict__) for u in users]
    return PaginatedResponse(data=data, total=total, offset=offset, limit=limit)


@router.get("/{user_id}", response_model=ResponseModel[UserResponse], summary="사용자 상세 조회")
def get_user(
    user_id: str,
    service: UserService = Depends(get_user_service),
):
    """사용자 ID로 단건 조회합니다."""
    user = service.get_user(user_id)
    return ResponseModel(data=UserResponse(**user.__dict__))


@router.post("/sync", response_model=ResponseModel[UserResponse], status_code=200, summary="사용자 동기화")
def sync_user(
    body: UserSyncRequest,
    service: UserService = Depends(get_user_service),
):
    """외부 시스템으로부터 사용자 정보를 동기화합니다. (없으면 신규 등록, 있으면 갱신)"""
    user = service.sync_user(
        user_id=body.user_id,
        user_nm=body.user_nm,
        email=body.email,
        dept_nm=body.dept_nm,
        emp_no=body.emp_no,
        ext_system_id=body.ext_system_id,
    )
    return ResponseModel(data=UserResponse(**user.__dict__), message="사용자 동기화가 완료되었습니다.")


@router.put("/{user_id}", response_model=ResponseModel[UserResponse], summary="사용자 수정")
def update_user(
    user_id: str,
    body: UserUpdateRequest,
    service: UserService = Depends(get_user_service),
):
    """사용자 정보를 수정합니다."""
    user = service.update_user(
        user_id=user_id,
        user_nm=body.user_nm,
        email=body.email,
        dept_nm=body.dept_nm,
        emp_no=body.emp_no,
        use_yn=body.use_yn,
    )
    return ResponseModel(data=UserResponse(**user.__dict__), message="사용자 정보가 수정되었습니다.")
