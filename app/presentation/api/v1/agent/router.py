"""
에이전트 API 라우터 모듈
에이전트 관리 및 구성원 관련 엔드포인트를 제공합니다.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.application.agent.services import AgentService
from app.core.database import get_db
from app.domain.agent.entities import AgentStatus
from app.infrastructure.repositories.agent_repository import (
    SyncAgentMemberRepository,
    SyncAgentRepository,
)
from app.infrastructure.repositories.user_repository import SyncUserRepository
from app.infrastructure.unit_of_work.agent_uow import SyncAgentUnitOfWork
from app.presentation.api.v1.agent.schemas import (
    AgentCreateRequest,
    AgentDeleteRequest,
    AgentMemberAddRequest,
    AgentMemberResponse,
    AgentResponse,
    AgentUpdateRequest,
    PaginatedResponse,
    ResponseModel,
)

router = APIRouter()


def get_agent_service(db: Session = Depends(get_db)) -> AgentService:
    """
    에이전트 서비스 의존성 팩토리 함수

    - uow: create_agent 전용 Unit of Work (트랜잭션 경계를 서비스 레이어에서 제어)
    - agent_repo / member_repo / user_repo: 조회·단건 수정용 (get_db 레벨 트랜잭션)
    모두 동일한 db 세션을 공유하므로 트랜잭션 충돌이 없습니다.
    """
    return AgentService(
        uow=SyncAgentUnitOfWork(db),
        agent_repo=SyncAgentRepository(db),
        member_repo=SyncAgentMemberRepository(db),
        user_repo=SyncUserRepository(db),
    )


@router.get("/", response_model=PaginatedResponse[AgentResponse], summary="에이전트 목록 조회")
def get_agents(
    status: AgentStatus | None = Query(None, description="에이전트 상태 필터"),
    owner_user_id: str | None = Query(None, description="소유자 사용자 ID 필터"),
    offset: int = Query(0, ge=0, description="조회 시작 위치"),
    limit: int = Query(20, ge=1, le=100, description="조회 건수"),
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 목록을 조회합니다. (상태 필터, 페이징 지원)"""
    agents, total = service.get_agents(
        status=status,
        owner_user_id=owner_user_id,
        offset=offset,
        limit=limit,
    )
    data = [AgentResponse(**a.__dict__) for a in agents]
    return PaginatedResponse(data=data, total=total, offset=offset, limit=limit)


@router.get("/{agent_id}", response_model=ResponseModel[AgentResponse], summary="에이전트 상세 조회")
def get_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 ID로 단건 조회합니다."""
    agent = service.get_agent(agent_id)
    return ResponseModel(data=AgentResponse(**agent.__dict__))


@router.post("/", response_model=ResponseModel[AgentResponse], status_code=201, summary="에이전트 등록")
def create_agent(
    body: AgentCreateRequest,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트를 신규 등록(신청)합니다. 초기 상태는 PENDING입니다."""
    agent = service.create_agent(
        agent_nm=body.agent_nm,
        owner_user_id=body.owner_user_id,
        agent_desc=body.agent_desc,
        task_no=body.task_no,
        team_nm=body.team_nm,
        charge_nm=body.charge_nm,
        group1_cd=body.group1_cd,
        group2_cd=body.group2_cd,
        reg_user_id=body.reg_user_id,
    )
    return ResponseModel(data=AgentResponse(**agent.__dict__), message="에이전트가 등록되었습니다.")


@router.put("/{agent_id}", response_model=ResponseModel[AgentResponse], summary="에이전트 수정")
def update_agent(
    agent_id: str,
    body: AgentUpdateRequest,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 정보를 수정합니다."""
    agent = service.update_agent(
        agent_id=agent_id,
        agent_nm=body.agent_nm,
        upd_user_id=body.upd_user_id,
        agent_desc=body.agent_desc,
        task_no=body.task_no,
        team_nm=body.team_nm,
        charge_nm=body.charge_nm,
        group1_cd=body.group1_cd,
        group2_cd=body.group2_cd,
    )
    return ResponseModel(data=AgentResponse(**agent.__dict__), message="에이전트 정보가 수정되었습니다.")


@router.delete("/{agent_id}", response_model=ResponseModel[AgentResponse], summary="에이전트 삭제 요청")
def request_delete_agent(
    agent_id: str,
    body: AgentDeleteRequest,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 삭제를 요청합니다. 상태가 DELETE_PENDING으로 변경됩니다."""
    agent = service.request_delete_agent(agent_id=agent_id, del_user_id=body.del_user_id)
    return ResponseModel(data=AgentResponse(**agent.__dict__), message="에이전트 삭제가 요청되었습니다.")


@router.get(
    "/{agent_id}/members",
    response_model=ResponseModel[list[AgentMemberResponse]],
    summary="에이전트 구성원 목록 조회",
)
def get_agent_members(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 구성원 목록을 조회합니다."""
    members = service.get_agent_members(agent_id)
    data = [AgentMemberResponse(**m.__dict__) for m in members]
    return ResponseModel(data=data)


@router.post(
    "/{agent_id}/members",
    response_model=ResponseModel[AgentMemberResponse],
    status_code=201,
    summary="에이전트 구성원 추가",
)
def add_agent_member(
    agent_id: str,
    body: AgentMemberAddRequest,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 구성원을 추가합니다."""
    member = service.add_agent_member(
        agent_id=agent_id,
        user_id=body.user_id,
        role_cd=body.role_cd,
        reg_user_id=body.reg_user_id,
    )
    return ResponseModel(data=AgentMemberResponse(**member.__dict__), message="구성원이 추가되었습니다.")


@router.delete(
    "/{agent_id}/members/{member_id}",
    response_model=ResponseModel[None],
    summary="에이전트 구성원 제거",
)
def remove_agent_member(
    agent_id: str,
    member_id: int,
    service: AgentService = Depends(get_agent_service),
):
    """에이전트 구성원을 제거합니다."""
    service.remove_agent_member(agent_id=agent_id, member_id=member_id)
    return ResponseModel(data=None, message="구성원이 제거되었습니다.")
