"""
동의 API 라우터 모듈
동의 항목 관리 및 에이전트 동의 처리 엔드포인트를 제공합니다.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.application.consent.services import ConsentService
from app.core.database import get_db
from app.infrastructure.repositories.agent_repository import SyncAgentRepository
from app.infrastructure.repositories.consent_repository import (
    SyncAgentConsentRepository,
    SyncAgentConsentValueRepository,
    SyncConsentItemRepository,
)
from app.presentation.api.v1.consent.schemas import (
    AgentConsentRequest,
    AgentConsentResponse,
    AgentConsentValueResponse,
    ConsentItemCreateRequest,
    ConsentItemResponse,
    ResponseModel,
)

router = APIRouter()


def get_consent_service(db: Session = Depends(get_db)) -> ConsentService:
    """동의 서비스 의존성 팩토리 함수"""
    return ConsentService(
        consent_item_repo=SyncConsentItemRepository(db),
        agent_consent_repo=SyncAgentConsentRepository(db),
        consent_value_repo=SyncAgentConsentValueRepository(db),
        agent_repo=SyncAgentRepository(db),
    )


@router.get("/items", response_model=ResponseModel[list[ConsentItemResponse]], summary="동의 항목 목록 조회")
def get_consent_items(
    use_yn: str | None = Query(None, description="사용 여부 필터 (Y/N)"),
    service: ConsentService = Depends(get_consent_service),
):
    """동의 항목 전체 목록을 조회합니다."""
    items = service.get_consent_items(use_yn=use_yn)
    data = [ConsentItemResponse(**i.__dict__) for i in items]
    return ResponseModel(data=data)


@router.post(
    "/items",
    response_model=ResponseModel[ConsentItemResponse],
    status_code=201,
    summary="동의 항목 등록",
)
def create_consent_item(
    body: ConsentItemCreateRequest,
    service: ConsentService = Depends(get_consent_service),
):
    """동의 항목을 등록합니다."""
    item = service.create_consent_item(
        item_nm=body.item_nm,
        item_type_cd=body.item_type_cd,
        item_desc=body.item_desc,
        sort_order=body.sort_order,
        required_yn=body.required_yn,
        use_yn=body.use_yn,
    )
    return ResponseModel(data=ConsentItemResponse(**item.__dict__), message="동의 항목이 등록되었습니다.")


@router.get(
    "/agents/{agent_id}",
    response_model=ResponseModel[list[AgentConsentResponse]],
    summary="에이전트 동의 내역 조회",
)
def get_agent_consents(
    agent_id: str,
    service: ConsentService = Depends(get_consent_service),
):
    """에이전트 ID로 동의 내역 목록을 조회합니다."""
    consents = service.get_agent_consents(agent_id)
    data = []
    for c in consents:
        consent_dict = c.__dict__.copy()
        consent_dict["values"] = [AgentConsentValueResponse(**v.__dict__) for v in c.values]
        data.append(AgentConsentResponse(**consent_dict))
    return ResponseModel(data=data)


@router.post(
    "/agents/{agent_id}",
    response_model=ResponseModel[AgentConsentResponse],
    status_code=200,
    summary="에이전트 동의 처리",
)
def process_agent_consent(
    agent_id: str,
    body: AgentConsentRequest,
    service: ConsentService = Depends(get_consent_service),
):
    """에이전트 동의를 처리합니다. 기존 동의가 있으면 갱신합니다."""
    consent = service.process_agent_consent(
        agent_id=agent_id,
        consent_item_id=body.consent_item_id,
        user_id=body.user_id,
        agree_yn=body.agree_yn,
        text_values=body.text_values,
    )
    consent_dict = consent.__dict__.copy()
    consent_dict["values"] = [AgentConsentValueResponse(**v.__dict__) for v in consent.values]
    return ResponseModel(
        data=AgentConsentResponse(**consent_dict),
        message="동의가 처리되었습니다.",
    )
