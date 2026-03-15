"""
코드 도메인 리포지토리 인터페이스 모듈
ABC를 사용하여 코드 그룹/상세에 대한 추상 리포지토리를 정의합니다.
구현체는 infrastructure 레이어에서 제공합니다.
"""
from abc import ABC, abstractmethod

from app.domain.code.entities import CodeDetail, CodeGroup


class AbstractCodeGroupRepository(ABC):
    """코드 그룹 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all(self, use_yn: str | None = None) -> list[CodeGroup]:
        """코드 그룹 전체 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, group_cd: str) -> CodeGroup | None:
        """코드 그룹 코드로 단건 조회합니다."""
        ...

    @abstractmethod
    def save(self, code_group: CodeGroup) -> CodeGroup:
        """코드 그룹을 저장(등록)합니다."""
        ...

    @abstractmethod
    def update(self, code_group: CodeGroup) -> CodeGroup:
        """코드 그룹 정보를 수정합니다."""
        ...

    @abstractmethod
    def exists_by_id(self, group_cd: str) -> bool:
        """코드 그룹 코드 존재 여부를 확인합니다."""
        ...


class AbstractCodeDetailRepository(ABC):
    """코드 상세 리포지토리 추상 인터페이스"""

    @abstractmethod
    def find_all_by_group(self, group_cd: str, use_yn: str | None = None) -> list[CodeDetail]:
        """그룹 코드에 속한 코드 상세 목록을 조회합니다."""
        ...

    @abstractmethod
    def find_by_id(self, group_cd: str, code_val: str) -> CodeDetail | None:
        """복합 PK로 코드 상세를 단건 조회합니다."""
        ...

    @abstractmethod
    def save(self, code_detail: CodeDetail) -> CodeDetail:
        """코드 상세를 저장(등록)합니다."""
        ...

    @abstractmethod
    def update(self, code_detail: CodeDetail) -> CodeDetail:
        """코드 상세 정보를 수정합니다."""
        ...

    @abstractmethod
    def exists_by_id(self, group_cd: str, code_val: str) -> bool:
        """코드 상세 존재 여부를 확인합니다."""
        ...
