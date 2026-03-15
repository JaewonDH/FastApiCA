"""
에이전트 Unit of Work 구현체 모듈
AbstractAgentUnitOfWork의 SQLAlchemy 동기 구현체를 제공합니다.
"""
from sqlalchemy.orm import Session

from app.domain.agent.unit_of_work import AbstractAgentUnitOfWork
from app.infrastructure.repositories.agent_repository import (
    SyncAgentMemberRepository,
    SyncAgentRepository,
)
from app.infrastructure.repositories.user_repository import SyncUserRepository


class SyncAgentUnitOfWork(AbstractAgentUnitOfWork):
    """
    에이전트 동기 Unit of Work 구현체
    동일한 Session을 agent_repo, member_repo, user_repo가 공유하여
    하나의 트랜잭션 안에서 모든 작업이 원자적으로 처리됩니다.
    """

    def __init__(self, session: Session) -> None:
        self._session = session
        # 세 리포지토리가 동일한 session을 공유 → 같은 트랜잭션 보장
        self.agent_repo = SyncAgentRepository(session)
        self.member_repo = SyncAgentMemberRepository(session)
        self.user_repo = SyncUserRepository(session)

    def commit(self) -> None:
        """트랜잭션을 커밋합니다."""
        self._session.commit()

    def rollback(self) -> None:
        """트랜잭션을 롤백합니다."""
        self._session.rollback()
