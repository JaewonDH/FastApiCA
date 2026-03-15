"""
코드 애플리케이션 서비스 모듈
코드 그룹/상세에 대한 비즈니스 로직을 구현합니다.
도메인 엔티티와 리포지토리 인터페이스만 사용합니다.
"""
from datetime import datetime

from app.core.exceptions import BusinessRuleError, DuplicateError, NotFoundError
from app.domain.code.entities import CodeDetail, CodeGroup
from app.domain.code.repositories import AbstractCodeDetailRepository, AbstractCodeGroupRepository


class CodeService:
    """코드 관리 서비스"""

    def __init__(
        self,
        code_group_repo: AbstractCodeGroupRepository,
        code_detail_repo: AbstractCodeDetailRepository,
    ):
        self._group_repo = code_group_repo
        self._detail_repo = code_detail_repo

    # -------------------------------------------------------
    # 코드 그룹 관련 유즈케이스
    # -------------------------------------------------------
    def get_code_groups(self, use_yn: str | None = None) -> list[CodeGroup]:
        """코드 그룹 전체 목록을 조회합니다."""
        return self._group_repo.find_all(use_yn=use_yn)

    def get_code_group(self, group_cd: str) -> CodeGroup:
        """코드 그룹 코드로 단건 조회합니다."""
        group = self._group_repo.find_by_id(group_cd)
        if not group:
            raise NotFoundError("코드 그룹", group_cd)
        return group

    def create_code_group(
        self,
        group_cd: str,
        group_nm: str,
        group_desc: str | None,
        reg_user_id: str,
        use_yn: str = "Y",
    ) -> CodeGroup:
        """코드 그룹을 등록합니다."""
        # 중복 검사
        if self._group_repo.exists_by_id(group_cd):
            raise DuplicateError("코드 그룹", "group_cd", group_cd)

        group = CodeGroup(
            group_cd=group_cd,
            group_nm=group_nm,
            group_desc=group_desc,
            use_yn=use_yn,
            reg_user_id=reg_user_id,
        )
        return self._group_repo.save(group)

    def update_code_group(
        self,
        group_cd: str,
        group_nm: str,
        group_desc: str | None,
        upd_user_id: str,
        use_yn: str = "Y",
    ) -> CodeGroup:
        """코드 그룹 정보를 수정합니다."""
        group = self._group_repo.find_by_id(group_cd)
        if not group:
            raise NotFoundError("코드 그룹", group_cd)

        group.group_nm = group_nm
        group.group_desc = group_desc
        group.use_yn = use_yn
        group.upd_user_id = upd_user_id
        return self._group_repo.update(group)

    # -------------------------------------------------------
    # 코드 상세 관련 유즈케이스
    # -------------------------------------------------------
    def get_code_details(self, group_cd: str, use_yn: str | None = None) -> list[CodeDetail]:
        """그룹 코드에 속한 코드 상세 목록을 조회합니다."""
        # 그룹 존재 여부 확인
        if not self._group_repo.exists_by_id(group_cd):
            raise NotFoundError("코드 그룹", group_cd)
        return self._detail_repo.find_all_by_group(group_cd, use_yn=use_yn)

    def create_code_detail(
        self,
        group_cd: str,
        code_val: str,
        code_nm: str,
        reg_user_id: str,
        code_desc: str | None = None,
        sort_order: int = 0,
        use_yn: str = "Y",
    ) -> CodeDetail:
        """코드 상세를 등록합니다."""
        # 그룹 존재 여부 확인
        if not self._group_repo.exists_by_id(group_cd):
            raise NotFoundError("코드 그룹", group_cd)

        # 중복 검사
        if self._detail_repo.exists_by_id(group_cd, code_val):
            raise DuplicateError("코드 상세", "code_val", f"{group_cd}/{code_val}")

        detail = CodeDetail(
            group_cd=group_cd,
            code_val=code_val,
            code_nm=code_nm,
            code_desc=code_desc,
            sort_order=sort_order,
            use_yn=use_yn,
            reg_user_id=reg_user_id,
        )
        return self._detail_repo.save(detail)

    def update_code_detail(
        self,
        group_cd: str,
        code_val: str,
        code_nm: str,
        upd_user_id: str,
        code_desc: str | None = None,
        sort_order: int = 0,
        use_yn: str = "Y",
    ) -> CodeDetail:
        """코드 상세 정보를 수정합니다."""
        detail = self._detail_repo.find_by_id(group_cd, code_val)
        if not detail:
            raise NotFoundError("코드 상세", f"{group_cd}/{code_val}")

        detail.code_nm = code_nm
        detail.code_desc = code_desc
        detail.sort_order = sort_order
        detail.use_yn = use_yn
        detail.upd_user_id = upd_user_id
        return self._detail_repo.update(detail)
