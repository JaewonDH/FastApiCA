"""
권한 도메인 리포지토리 인터페이스 모듈
ABC를 사용하여 외부 권한 마스터 및 사용자 외부 권한 추상 리포지토리를 정의합니다.
"""
from abc import ABC, abstractmethod

from app.domain.permission.entities import ExtPermission, UserExtPermission


class AbstractExtPermissionRepository(ABC):
    """외부 권한 마스터 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all(self, use_yn: str | None = None) -> list[ExtPermission]:
        """외부 권한 마스터 전체 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, ext_permission_id: str) -> ExtPermission | None:
        """외부 권한 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def find_by_code(self, permission_cd: str) -> ExtPermission | None:
        """권한 코드로 외부 권한을 조회합니다."""
        ...

    @abstractmethod
    def save(self, permission: ExtPermission) -> ExtPermission:
        """외부 권한 마스터를 저장합니다."""
        ...

    @abstractmethod
    def exists_by_code(self, permission_cd: str) -> bool:
        """권한 코드 존재 여부를 확인합니다."""
        ...


class AbstractUserExtPermissionRepository(ABC):
    """사용자 외부 권한 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all_by_user(self, user_id: str) -> list[UserExtPermission]:
        """사용자 ID로 외부 권한 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, user_ext_permission_id: str) -> UserExtPermission | None:
        """사용자 외부 권한 ID로 단건 조회합니다."""
        ...

    @abstractmethod
    def find_by_user_and_permission(
        self, user_id: str, ext_permission_id: str
    ) -> UserExtPermission | None:
        """사용자 ID와 외부 권한 ID로 조회합니다."""
        ...

    @abstractmethod
    def save(self, user_permission: UserExtPermission) -> UserExtPermission:
        """사용자 외부 권한을 저장합니다."""
        ...

    @abstractmethod
    def update(self, user_permission: UserExtPermission) -> UserExtPermission:
        """사용자 외부 권한을 수정합니다."""
        ...

    @abstractmethod
    def delete(self, user_ext_permission_id: str) -> None:
        """사용자 외부 권한을 삭제합니다."""
        ...
