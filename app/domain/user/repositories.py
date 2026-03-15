"""
사용자 도메인 리포지토리 인터페이스 모듈
ABC를 사용하여 사용자에 대한 추상 리포지토리를 정의합니다.
"""
from abc import ABC, abstractmethod

from app.domain.user.entities import SyncStatus, User


class AbstractUserRepository(ABC):
    """사용자 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all(
        self,
        use_yn: str | None = None,
        sync_status: SyncStatus | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """사용자 목록을 조회합니다. (총 건수 포함)"""
        ...

    @abstractmethod
    def find_by_id(self, user_id: str) -> User | None:
        """사용자 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def find_by_email(self, email: str) -> User | None:
        """이메일로 사용자를 조회합니다."""
        ...

    @abstractmethod
    def save(self, user: User) -> User:
        """사용자를 저장(등록/갱신)합니다."""
        ...

    @abstractmethod
    def update(self, user: User) -> User:
        """사용자 정보를 수정합니다."""
        ...

    @abstractmethod
    def exists_by_id(self, user_id: str) -> bool:
        """사용자 ID 존재 여부를 확인합니다."""
        ...
