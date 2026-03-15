"""
동의 도메인 리포지토리 인터페이스 모듈
ABC를 사용하여 동의 관련 추상 리포지토리를 정의합니다.
"""
from abc import ABC, abstractmethod

from app.domain.consent.entities import AgentConsent, AgentConsentValue, ConsentItem


class AbstractConsentItemRepository(ABC):
    """동의 항목 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all(self, use_yn: str | None = None) -> list[ConsentItem]:
        """동의 항목 전체 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, consent_item_id: str) -> ConsentItem | None:
        """동의 항목 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def save(self, item: ConsentItem) -> ConsentItem:
        """동의 항목을 저장(등록)합니다."""
        ...

    @abstractmethod
    def exists_by_id(self, consent_item_id: str) -> bool:
        """동의 항목 ID 존재 여부를 확인합니다."""
        ...


class AbstractAgentConsentRepository(ABC):
    """에이전트 동의 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all_by_agent(self, agent_id: str) -> list[AgentConsent]:
        """에이전트 ID로 동의 내역 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, agent_consent_id: str) -> AgentConsent | None:
        """에이전트 동의 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def find_by_agent_and_item(self, agent_id: str, consent_item_id: str) -> AgentConsent | None:
        """에이전트 ID와 동의 항목 ID로 조회합니다."""
        ...

    @abstractmethod
    def save(self, consent: AgentConsent) -> AgentConsent:
        """에이전트 동의를 저장합니다."""
        ...

    @abstractmethod
    def update(self, consent: AgentConsent) -> AgentConsent:
        """에이전트 동의를 수정합니다."""
        ...


class AbstractAgentConsentValueRepository(ABC):
    """에이전트 동의 값 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all_by_consent(self, agent_consent_id: str) -> list[AgentConsentValue]:
        """에이전트 동의 ID로 텍스트 값 목록을 조회합니다."""
        ...

    @abstractmethod
    def save(self, value: AgentConsentValue) -> AgentConsentValue:
        """에이전트 동의 값을 저장합니다."""
        ...

    @abstractmethod
    def delete_by_consent_id(self, agent_consent_id: str) -> None:
        """에이전트 동의 ID에 해당하는 모든 값을 삭제합니다."""
        ...
