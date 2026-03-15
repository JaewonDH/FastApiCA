"""
승인 API 라우터 모듈
승인 요청 처리 엔드포인트를 제공합니다.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.application.approval.services import ApprovalService
from app.core.database import get_db
from app.domain.approval.entities import ApprovalReqStatus, ApprovalReqType
from app.infrastructure.repositories.agent_repository import SyncAgentRepository
from app.infrastructure.repositories.approval_repository import (
    SyncAgentHistoryRepository,
    SyncApprovalRequestRepository,
)
from app.presentation.api.v1.approval.schemas import (
    ApprovalProcessRequest,
    ApprovalRejectRequest,
    ApprovalResponse,
    PaginatedResponse,
    ResponseModel,
)

router = APIRouter()


def get_approval_service(db: Session = Depends(get_db)) -> ApprovalService:
    """승인 서비스 의존성 팩토리 함수"""
    return ApprovalService(
        approval_repo=SyncApprovalRequestRepository(db),
        history_repo=SyncAgentHistoryRepository(db),
        agent_repo=SyncAgentRepository(db),
    )


@router.get("/", response_model=PaginatedResponse[ApprovalResponse], summary="승인 요청 목록 조회")
def get_approvals(
    req_type_cd: ApprovalReqType | None = Query(None, description="요청 유형 필터 (CREATE/DELETE)"),
    req_status_cd: ApprovalReqStatus | None = Query(None, description="요청 상태 필터 (PENDING/APPROVED/REJECTED)"),
    agent_id: str | None = Query(None, description="에이전트 ID 필터"),
    offset: int = Query(0, ge=0, description="조회 시작 위치"),
    limit: int = Query(20, ge=1, le=100, description="조회 건수"),
    service: ApprovalService = Depends(get_approval_service),
):
    """승인 요청 목록을 조회합니다. (유형/상태 필터, 페이징 지원)"""
    approvals, total = service.get_approvals(
        req_type_cd=req_type_cd,
        req_status_cd=req_status_cd,
        agent_id=agent_id,
        offset=offset,
        limit=limit,
    )
    data = [ApprovalResponse(**a.__dict__) for a in approvals]
    return PaginatedResponse(data=data, total=total, offset=offset, limit=limit)


@router.get("/{approval_req_id}", response_model=ResponseModel[ApprovalResponse], summary="승인 요청 상세 조회")
def get_approval(
    approval_req_id: int,
    service: ApprovalService = Depends(get_approval_service),
):
    """승인 요청 ID로 단건 조회합니다."""
    approval = service.get_approval(approval_req_id)
    return ResponseModel(data=ApprovalResponse(**approval.__dict__))


@router.post(
    "/{approval_req_id}/approve",
    response_model=ResponseModel[ApprovalResponse],
    summary="승인 처리",
)
def approve(
    approval_req_id: int,
    body: ApprovalProcessRequest,
    service: ApprovalService = Depends(get_approval_service),
):
    """승인 요청을 승인 처리합니다. 에이전트 상태가 DEV로 변경됩니다."""
    approval = service.approve(
        approval_req_id=approval_req_id,
        process_user_id=body.process_user_id,
    )
    return ResponseModel(data=ApprovalResponse(**approval.__dict__), message="승인 처리가 완료되었습니다.")


@router.post(
    "/{approval_req_id}/reject",
    response_model=ResponseModel[ApprovalResponse],
    summary="반려 처리",
)
def reject(
    approval_req_id: int,
    body: ApprovalRejectRequest,
    service: ApprovalService = Depends(get_approval_service),
):
    """승인 요청을 반려 처리합니다. 에이전트 상태가 REJECTED로 변경됩니다."""
    approval = service.reject(
        approval_req_id=approval_req_id,
        process_user_id=body.process_user_id,
        reject_reason=body.reject_reason,
    )
    return ResponseModel(data=ApprovalResponse(**approval.__dict__), message="반려 처리가 완료되었습니다.")
