"""
권한 애플리케이션 서비스 모듈
외부 권한 마스터 관리 및 사용자 권한 부여/해제에 대한 비즈니스 로직을 구현합니다.
"""
import uuid
from datetime import datetime

from app.core.exceptions import BusinessRuleError, DuplicateError, NotFoundError
from app.domain.permission.entities import ExtPermission, UserExtPermission
from app.domain.permission.repositories import (
    AbstractExtPermissionRepository,
    AbstractUserExtPermissionRepository,
)
from app.domain.user.repositories import AbstractUserRepository


class PermissionService:
    """권한 관리 서비스"""

    def __init__(
        self,
        ext_permission_repo: AbstractExtPermissionRepository,
        user_ext_permission_repo: AbstractUserExtPermissionRepository,
        user_repo: AbstractUserRepository,
    ):
        self._ext_perm_repo = ext_permission_repo
        self._user_perm_repo = user_ext_permission_repo
        self._user_repo = user_repo

    def get_ext_permissions(self, use_yn: str | None = None) -> list[ExtPermission]:
        """외부 권한 마스터 전체 목록을 조회합니다."""
        return self._ext_perm_repo.find_all(use_yn=use_yn)

    def create_ext_permission(
        self,
        permission_cd: str,
        permission_nm: str,
        description: str | None = None,
        use_yn: str = "Y",
    ) -> ExtPermission:
        """외부 권한 마스터를 등록합니다."""
        # 권한 코드 중복 검사
        if self._ext_perm_repo.exists_by_code(permission_cd):
            raise DuplicateError("외부 권한", "permission_cd", permission_cd)

        perm_id = str(uuid.uuid4())
        permission = ExtPermission(
            ext_permission_id=perm_id,
            permission_cd=permission_cd,
            permission_nm=permission_nm,
            description=description,
            use_yn=use_yn,
        )
        return self._ext_perm_repo.save(permission)

    def get_user_permissions(self, user_id: str) -> list[UserExtPermission]:
        """사용자 외부 권한 목록을 조회합니다."""
        if not self._user_repo.exists_by_id(user_id):
            raise NotFoundError("사용자", user_id)
        return self._user_perm_repo.find_all_by_user(user_id)

    def grant_user_permission(
        self,
        user_id: str,
        ext_permission_id: str,
        expire_dt: datetime | None = None,
    ) -> UserExtPermission:
        """사용자에게 외부 권한을 부여합니다."""
        # 사용자 존재 여부 확인
        if not self._user_repo.exists_by_id(user_id):
            raise NotFoundError("사용자", user_id)

        # 권한 마스터 존재 여부 확인
        permission = self._ext_perm_repo.find_by_id(ext_permission_id)
        if not permission:
            raise NotFoundError("외부 권한", ext_permission_id)

        if permission.use_yn != "Y":
            raise BusinessRuleError("사용 불가 상태의 권한은 부여할 수 없습니다.")

        # 이미 부여된 권한인지 확인
        existing = self._user_perm_repo.find_by_user_and_permission(user_id, ext_permission_id)
        if existing:
            if existing.grant_yn == "Y":
                raise DuplicateError("사용자 외부 권한", "user_id+ext_permission_id", f"{user_id}/{ext_permission_id}")
            # 기존에 해제된 권한이면 재부여
            existing.grant_yn = "Y"
            existing.grant_dt = datetime.now()
            existing.expire_dt = expire_dt
            return self._user_perm_repo.update(existing)

        # 신규 권한 부여
        user_perm_id = str(uuid.uuid4())
        user_permission = UserExtPermission(
            user_ext_permission_id=user_perm_id,
            user_id=user_id,
            ext_permission_id=ext_permission_id,
            grant_yn="Y",
            grant_dt=datetime.now(),
            expire_dt=expire_dt,
        )
        return self._user_perm_repo.save(user_permission)

    def revoke_user_permission(self, user_id: str, ext_permission_id: str) -> None:
        """사용자의 외부 권한을 해제합니다.
        ext_permission_id는 user_ext_permission_id 또는 ext_permission_id 모두 허용합니다.
        먼저 user_ext_permission_id로 직접 조회 후, 없으면 ext_permission_id로 조회합니다.
        """
        # 사용자 존재 여부 확인
        if not self._user_repo.exists_by_id(user_id):
            raise NotFoundError("사용자", user_id)

        # user_ext_permission_id로 직접 조회 시도
        existing = self._user_perm_repo.find_by_id(ext_permission_id)
        if existing and existing.user_id == user_id:
            self._user_perm_repo.delete(existing.user_ext_permission_id)
            return

        # ext_permission_id로 조회 시도
        existing = self._user_perm_repo.find_by_user_and_permission(user_id, ext_permission_id)
        if not existing:
            raise NotFoundError("사용자 외부 권한", f"{user_id}/{ext_permission_id}")

        # 권한 삭제
        self._user_perm_repo.delete(existing.user_ext_permission_id)
