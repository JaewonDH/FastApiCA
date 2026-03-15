"""
에이전트 Unit of Work 인터페이스 모듈
트랜잭션 경계를 서비스 레이어에서 제어하기 위한 추상 인터페이스를 정의합니다.
도메인 레이어에 속하므로 SQLAlchemy 등 인프라 의존성을 포함하지 않습니다.
"""
from abc import ABC, abstractmethod
from types import TracebackType
from typing import Type

from app.domain.agent.repositories import (
    AbstractAgentMemberRepository,
    AbstractAgentRepository,
)
from app.domain.user.repositories import AbstractUserRepository


class AbstractAgentUnitOfWork(ABC):
    """
    에이전트 Unit of Work 추상 인터페이스
    create_agent처럼 여러 리포지토리를 하나의 트랜잭션으로 묶어야 하는 경우에 사용합니다.

    사용 예시:
        with uow:
            uow.agent_repo.save(agent)
            uow.member_repo.save(member)
            uow.commit()
    """

    # 하위 클래스에서 반드시 초기화해야 하는 리포지토리
    agent_repo: AbstractAgentRepository
    member_repo: AbstractAgentMemberRepository
    user_repo: AbstractUserRepository

    def __enter__(self) -> "AbstractAgentUnitOfWork":
        """with 블록 진입 시 호출됩니다."""
        return self

    def __exit__(
        self,
        exc_type: Type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """
        with 블록 종료 시 호출됩니다.
        예외가 발생한 경우 자동으로 rollback합니다.
        정상 종료라도 commit은 호출하지 않습니다 — 반드시 명시적으로 commit() 호출 필요.
        """
        if exc_type is not None:
            self.rollback()

    @abstractmethod
    def commit(self) -> None:
        """트랜잭션을 커밋합니다."""
        raise NotImplementedError

    @abstractmethod
    def rollback(self) -> None:
        """트랜잭션을 롤백합니다."""
        raise NotImplementedError
