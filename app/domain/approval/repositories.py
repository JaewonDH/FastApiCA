"""
승인 도메인 리포지토리 인터페이스 모듈
ABC를 사용하여 승인 요청 및 에이전트 이력 추상 리포지토리를 정의합니다.
"""
from abc import ABC, abstractmethod

from app.domain.approval.entities import (
    AgentHistory,
    ApprovalRequest,
    ApprovalReqStatus,
    ApprovalReqType,
)


class AbstractApprovalRequestRepository(ABC):
    """승인 요청 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all(
        self,
        req_type_cd: ApprovalReqType | None = None,
        req_status_cd: ApprovalReqStatus | None = None,
        agent_id: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[ApprovalRequest], int]:
        """승인 요청 목록을 조회합니다. (총 건수 포함)"""
        ...

    @abstractmethod
    def find_by_id(self, approval_req_id: int) -> ApprovalRequest | None:
        """승인 요청 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def find_pending_by_agent(self, agent_id: str) -> ApprovalRequest | None:
        """에이전트 ID로 대기 중인 승인 요청을 조회합니다."""
        ...

    @abstractmethod
    def save(self, approval: ApprovalRequest) -> ApprovalRequest:
        """승인 요청을 저장합니다."""
        ...

    @abstractmethod
    def update(self, approval: ApprovalRequest) -> ApprovalRequest:
        """승인 요청 정보를 수정합니다."""
        ...


class AbstractAgentHistoryRepository(ABC):
    """에이전트 이력 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all_by_agent(self, agent_id: str) -> list[AgentHistory]:
        """에이전트 ID로 이력 목록을 조회합니다."""
        ...

    @abstractmethod
    def save(self, history: AgentHistory) -> AgentHistory:
        """에이전트 이력을 저장합니다."""
        ...
