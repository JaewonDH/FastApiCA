"""
권한 API 라우터 모듈
외부 권한 마스터 및 사용자 권한 부여/해제 엔드포인트를 제공합니다.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.application.permission.services import PermissionService
from app.core.database import get_db
from app.infrastructure.repositories.permission_repository import (
    SyncExtPermissionRepository,
    SyncUserExtPermissionRepository,
)
from app.infrastructure.repositories.user_repository import SyncUserRepository
from app.presentation.api.v1.permission.schemas import (
    ExtPermissionCreateRequest,
    ExtPermissionResponse,
    ResponseModel,
    UserExtPermissionResponse,
    UserPermissionGrantRequest,
)

router = APIRouter()


def get_permission_service(db: Session = Depends(get_db)) -> PermissionService:
    """권한 서비스 의존성 팩토리 함수"""
    return PermissionService(
        ext_permission_repo=SyncExtPermissionRepository(db),
        user_ext_permission_repo=SyncUserExtPermissionRepository(db),
        user_repo=SyncUserRepository(db),
    )


@router.get("/ext", response_model=ResponseModel[list[ExtPermissionResponse]], summary="외부 권한 마스터 목록 조회")
def get_ext_permissions(
    use_yn: str | None = Query(None, description="사용 여부 필터 (Y/N)"),
    service: PermissionService = Depends(get_permission_service),
):
    """외부 권한 마스터 전체 목록을 조회합니다."""
    permissions = service.get_ext_permissions(use_yn=use_yn)
    data = [ExtPermissionResponse(**p.__dict__) for p in permissions]
    return ResponseModel(data=data)


@router.post(
    "/ext",
    response_model=ResponseModel[ExtPermissionResponse],
    status_code=201,
    summary="외부 권한 마스터 등록",
)
def create_ext_permission(
    body: ExtPermissionCreateRequest,
    service: PermissionService = Depends(get_permission_service),
):
    """외부 권한 마스터를 등록합니다."""
    permission = service.create_ext_permission(
        permission_cd=body.permission_cd,
        permission_nm=body.permission_nm,
        description=body.description,
        use_yn=body.use_yn,
    )
    return ResponseModel(
        data=ExtPermissionResponse(**permission.__dict__),
        message="외부 권한이 등록되었습니다.",
    )


@router.get(
    "/users/{user_id}",
    response_model=ResponseModel[list[UserExtPermissionResponse]],
    summary="사용자 외부 권한 목록 조회",
)
def get_user_permissions(
    user_id: str,
    service: PermissionService = Depends(get_permission_service),
):
    """사용자의 외부 권한 목록을 조회합니다."""
    permissions = service.get_user_permissions(user_id)
    data = [UserExtPermissionResponse(**p.__dict__) for p in permissions]
    return ResponseModel(data=data)


@router.post(
    "/users/{user_id}",
    response_model=ResponseModel[UserExtPermissionResponse],
    status_code=200,
    summary="사용자 외부 권한 부여",
)
def grant_user_permission(
    user_id: str,
    body: UserPermissionGrantRequest,
    service: PermissionService = Depends(get_permission_service),
):
    """사용자에게 외부 권한을 부여합니다."""
    permission = service.grant_user_permission(
        user_id=user_id,
        ext_permission_id=body.ext_permission_id,
        expire_dt=body.expire_dt,
    )
    return ResponseModel(
        data=UserExtPermissionResponse(**permission.__dict__),
        message="권한이 부여되었습니다.",
    )


@router.delete(
    "/users/{user_id}/{permission_id}",
    response_model=ResponseModel[None],
    summary="사용자 외부 권한 해제",
)
def revoke_user_permission(
    user_id: str,
    permission_id: str,
    service: PermissionService = Depends(get_permission_service),
):
    """사용자의 외부 권한을 해제합니다."""
    service.revoke_user_permission(user_id=user_id, ext_permission_id=permission_id)
    return ResponseModel(data=None, message="권한이 해제되었습니다.")
