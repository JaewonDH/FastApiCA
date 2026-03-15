"""
코드 API 라우터 모듈
코드 그룹/상세 관리 엔드포인트를 제공합니다.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.application.code.services import CodeService
from app.core.database import get_db
from app.infrastructure.repositories.code_repository import (
    SyncCodeDetailRepository,
    SyncCodeGroupRepository,
)
from app.presentation.api.v1.code.schemas import (
    CodeDetailCreateRequest,
    CodeDetailResponse,
    CodeDetailUpdateRequest,
    CodeGroupCreateRequest,
    CodeGroupResponse,
    CodeGroupUpdateRequest,
    ResponseModel,
)

router = APIRouter()


def get_code_service(db: Session = Depends(get_db)) -> CodeService:
    """코드 서비스 의존성 팩토리 함수"""
    return CodeService(
        code_group_repo=SyncCodeGroupRepository(db),
        code_detail_repo=SyncCodeDetailRepository(db),
    )


@router.get("/groups", response_model=ResponseModel[list[CodeGroupResponse]], summary="코드 그룹 목록 조회")
def get_code_groups(
    use_yn: str | None = Query(None, description="사용 여부 필터 (Y/N)"),
    service: CodeService = Depends(get_code_service),
):
    """코드 그룹 전체 목록을 조회합니다."""
    groups = service.get_code_groups(use_yn=use_yn)
    data = [CodeGroupResponse(**g.__dict__) for g in groups]
    return ResponseModel(data=data)


@router.get("/groups/{group_cd}", response_model=ResponseModel[CodeGroupResponse], summary="코드 그룹 상세 조회")
def get_code_group(
    group_cd: str,
    service: CodeService = Depends(get_code_service),
):
    """코드 그룹 코드로 단건 조회합니다."""
    group = service.get_code_group(group_cd)
    return ResponseModel(data=CodeGroupResponse(**group.__dict__))


@router.post("/groups", response_model=ResponseModel[CodeGroupResponse], status_code=201, summary="코드 그룹 등록")
def create_code_group(
    body: CodeGroupCreateRequest,
    service: CodeService = Depends(get_code_service),
):
    """새로운 코드 그룹을 등록합니다."""
    group = service.create_code_group(
        group_cd=body.group_cd,
        group_nm=body.group_nm,
        group_desc=body.group_desc,
        reg_user_id=body.reg_user_id,
        use_yn=body.use_yn,
    )
    return ResponseModel(data=CodeGroupResponse(**group.__dict__), message="코드 그룹이 등록되었습니다.")


@router.put("/groups/{group_cd}", response_model=ResponseModel[CodeGroupResponse], summary="코드 그룹 수정")
def update_code_group(
    group_cd: str,
    body: CodeGroupUpdateRequest,
    service: CodeService = Depends(get_code_service),
):
    """코드 그룹 정보를 수정합니다."""
    group = service.update_code_group(
        group_cd=group_cd,
        group_nm=body.group_nm,
        group_desc=body.group_desc,
        upd_user_id=body.upd_user_id,
        use_yn=body.use_yn,
    )
    return ResponseModel(data=CodeGroupResponse(**group.__dict__), message="코드 그룹이 수정되었습니다.")


@router.get(
    "/groups/{group_cd}/details",
    response_model=ResponseModel[list[CodeDetailResponse]],
    summary="코드 상세 목록 조회",
)
def get_code_details(
    group_cd: str,
    use_yn: str | None = Query(None, description="사용 여부 필터 (Y/N)"),
    service: CodeService = Depends(get_code_service),
):
    """그룹 코드에 속한 코드 상세 목록을 조회합니다."""
    details = service.get_code_details(group_cd, use_yn=use_yn)
    data = [CodeDetailResponse(**d.__dict__) for d in details]
    return ResponseModel(data=data)


@router.post(
    "/groups/{group_cd}/details",
    response_model=ResponseModel[CodeDetailResponse],
    status_code=201,
    summary="코드 상세 등록",
)
def create_code_detail(
    group_cd: str,
    body: CodeDetailCreateRequest,
    service: CodeService = Depends(get_code_service),
):
    """코드 상세를 등록합니다."""
    detail = service.create_code_detail(
        group_cd=group_cd,
        code_val=body.code_val,
        code_nm=body.code_nm,
        reg_user_id=body.reg_user_id,
        code_desc=body.code_desc,
        sort_order=body.sort_order,
        use_yn=body.use_yn,
    )
    return ResponseModel(data=CodeDetailResponse(**detail.__dict__), message="코드 상세가 등록되었습니다.")


@router.put(
    "/groups/{group_cd}/details/{code_val}",
    response_model=ResponseModel[CodeDetailResponse],
    summary="코드 상세 수정",
)
def update_code_detail(
    group_cd: str,
    code_val: str,
    body: CodeDetailUpdateRequest,
    service: CodeService = Depends(get_code_service),
):
    """코드 상세 정보를 수정합니다."""
    detail = service.update_code_detail(
        group_cd=group_cd,
        code_val=code_val,
        code_nm=body.code_nm,
        upd_user_id=body.upd_user_id,
        code_desc=body.code_desc,
        sort_order=body.sort_order,
        use_yn=body.use_yn,
    )
    return ResponseModel(data=CodeDetailResponse(**detail.__dict__), message="코드 상세가 수정되었습니다.")
