"""
동의 애플리케이션 서비스 모듈
동의 항목 관리 및 에이전트 동의 처리에 대한 비즈니스 로직을 구현합니다.
"""
import uuid
from datetime import datetime

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.domain.agent.repositories import AbstractAgentRepository
from app.domain.consent.entities import AgentConsent, AgentConsentValue, ConsentItem, ConsentItemType
from app.domain.consent.repositories import (
    AbstractAgentConsentRepository,
    AbstractAgentConsentValueRepository,
    AbstractConsentItemRepository,
)


class ConsentService:
    """동의 관리 서비스"""

    def __init__(
        self,
        consent_item_repo: AbstractConsentItemRepository,
        agent_consent_repo: AbstractAgentConsentRepository,
        consent_value_repo: AbstractAgentConsentValueRepository,
        agent_repo: AbstractAgentRepository,
    ):
        self._item_repo = consent_item_repo
        self._consent_repo = agent_consent_repo
        self._value_repo = consent_value_repo
        self._agent_repo = agent_repo

    def get_consent_items(self, use_yn: str | None = None) -> list[ConsentItem]:
        """동의 항목 전체 목록을 조회합니다."""
        return self._item_repo.find_all(use_yn=use_yn)

    def create_consent_item(
        self,
        item_nm: str,
        item_type_cd: ConsentItemType,
        item_desc: str | None = None,
        sort_order: int = 0,
        required_yn: str = "Y",
        use_yn: str = "Y",
    ) -> ConsentItem:
        """동의 항목을 등록합니다."""
        item_id = str(uuid.uuid4())
        item = ConsentItem(
            consent_item_id=item_id,
            item_nm=item_nm,
            item_desc=item_desc,
            sort_order=sort_order,
            item_type_cd=item_type_cd,
            required_yn=required_yn,
            use_yn=use_yn,
        )
        return self._item_repo.save(item)

    def get_agent_consents(self, agent_id: str) -> list[AgentConsent]:
        """에이전트 ID로 동의 내역 목록을 조회합니다."""
        if not self._agent_repo.exists_by_id(agent_id):
            raise NotFoundError("에이전트", agent_id)
        return self._consent_repo.find_all_by_agent(agent_id)

    def process_agent_consent(
        self,
        agent_id: str,
        consent_item_id: str,
        user_id: str,
        agree_yn: str | None,
        text_values: list[str] | None = None,
    ) -> AgentConsent:
        """
        에이전트 동의를 처리합니다.
        동의 항목 유형에 따라 YN 또는 텍스트 값을 저장합니다.
        """
        # 에이전트 존재 여부 확인
        if not self._agent_repo.exists_by_id(agent_id):
            raise NotFoundError("에이전트", agent_id)

        # 동의 항목 존재 여부 확인
        item = self._item_repo.find_by_id(consent_item_id)
        if not item:
            raise NotFoundError("동의 항목", consent_item_id)

        # 항목 유형에 따른 유효성 검사
        if item.item_type_cd == ConsentItemType.YN and agree_yn is None:
            raise BusinessRuleError("YN 유형 동의 항목은 동의 여부(agree_yn)가 필수입니다.")
        if item.item_type_cd == ConsentItemType.TEXT and not text_values:
            if item.required_yn == "Y":
                raise BusinessRuleError("필수 TEXT 유형 동의 항목은 텍스트 값이 필요합니다.")

        # 기존 동의 내역 조회
        existing = self._consent_repo.find_by_agent_and_item(agent_id, consent_item_id)

        if existing:
            # 기존 동의 갱신
            existing.agree_yn = agree_yn
            consent = self._consent_repo.update(existing)

            # 텍스트 값 갱신 (기존 삭제 후 재등록)
            if item.item_type_cd == ConsentItemType.TEXT:
                self._value_repo.delete_by_consent_id(existing.agent_consent_id)
                if text_values:
                    for idx, text in enumerate(text_values):
                        value = AgentConsentValue(
                            consent_value_id=str(uuid.uuid4()),
                            agent_consent_id=existing.agent_consent_id,
                            text_value=text,
                            sort_order=idx,
                        )
                        self._value_repo.save(value)
        else:
            # 신규 동의 등록
            consent_id = str(uuid.uuid4())
            consent = AgentConsent(
                agent_consent_id=consent_id,
                agent_id=agent_id,
                consent_item_id=consent_item_id,
                user_id=user_id,
                agree_yn=agree_yn,
            )
            consent = self._consent_repo.save(consent)

            # 텍스트 값 등록
            if item.item_type_cd == ConsentItemType.TEXT and text_values:
                for idx, text in enumerate(text_values):
                    value = AgentConsentValue(
                        consent_value_id=str(uuid.uuid4()),
                        agent_consent_id=consent_id,
                        text_value=text,
                        sort_order=idx,
                    )
                    self._value_repo.save(value)

        return consent
