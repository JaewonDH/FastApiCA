"""
에이전트 도메인 리포지토리 인터페이스 모듈
ABC를 사용하여 에이전트 관련 추상 리포지토리를 정의합니다.
"""
from abc import ABC, abstractmethod

from app.domain.agent.entities import Agent, AgentMember, AgentStatus, AgentSystemAccess


class AbstractAgentRepository(ABC):
    """에이전트 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all(
        self,
        status: AgentStatus | None = None,
        owner_user_id: str | None = None,
        del_yn: str = "N",
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Agent], int]:
        """에이전트 목록을 조회합니다. (총 건수 포함)"""
        ...

    @abstractmethod
    def find_by_id(self, agent_id: str) -> Agent | None:
        """에이전트 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def save(self, agent: Agent) -> Agent:
        """에이전트를 저장(등록)합니다."""
        ...

    @abstractmethod
    def update(self, agent: Agent) -> Agent:
        """에이전트 정보를 수정합니다."""
        ...

    @abstractmethod
    def exists_by_id(self, agent_id: str) -> bool:
        """에이전트 ID 존재 여부를 확인합니다."""
        ...


class AbstractAgentMemberRepository(ABC):
    """에이전트 구성원 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all_by_agent(self, agent_id: str, use_yn: str | None = None) -> list[AgentMember]:
        """에이전트 ID로 구성원 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, agent_member_id: int) -> AgentMember | None:
        """구성원 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def find_by_agent_and_user(self, agent_id: str, user_id: str) -> AgentMember | None:
        """에이전트 ID와 사용자 ID로 구성원을 조회합니다."""
        ...

    @abstractmethod
    def save(self, member: AgentMember) -> AgentMember:
        """에이전트 구성원을 저장합니다."""
        ...

    @abstractmethod
    def update(self, member: AgentMember) -> AgentMember:
        """에이전트 구성원 정보를 수정합니다."""
        ...

    @abstractmethod
    def delete(self, agent_member_id: int) -> None:
        """에이전트 구성원을 삭제(소프트 삭제)합니다."""
        ...


class AbstractAgentSystemAccessRepository(ABC):
    """에이전트 시스템 접근 권한 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_by_user_id(self, user_id: str) -> AgentSystemAccess | None:
        """사용자 ID로 시스템 접근 권한을 조회합니다."""
        ...

    @abstractmethod
    def save(self, access: AgentSystemAccess) -> AgentSystemAccess:
        """시스템 접근 권한을 저장합니다."""
        ...

    @abstractmethod
    def update(self, access: AgentSystemAccess) -> AgentSystemAccess:
        """시스템 접근 권한을 수정합니다."""
        ...
