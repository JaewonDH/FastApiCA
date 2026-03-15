"""
사용자 애플리케이션 서비스 모듈
사용자 동기화 및 관리에 대한 비즈니스 로직을 구현합니다.
"""
from app.core.exceptions import NotFoundError
from app.domain.user.entities import SyncStatus, User
from app.domain.user.repositories import AbstractUserRepository


class UserService:
    """사용자 관리 서비스"""

    def __init__(self, user_repo: AbstractUserRepository):
        self._user_repo = user_repo

    def get_users(
        self,
        use_yn: str | None = None,
        sync_status: SyncStatus | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """사용자 목록을 조회합니다."""
        return self._user_repo.find_all(
            use_yn=use_yn,
            sync_status=sync_status,
            offset=offset,
            limit=limit,
        )

    def get_user(self, user_id: str) -> User:
        """사용자 ID로 단건 조회합니다."""
        user = self._user_repo.find_by_id(user_id)
        if not user:
            raise NotFoundError("사용자", user_id)
        return user

    def sync_user(
        self,
        user_id: str,
        user_nm: str,
        email: str | None = None,
        dept_nm: str | None = None,
        emp_no: str | None = None,
        ext_system_id: str | None = None,
    ) -> User:
        """
        외부 시스템으로부터 사용자를 동기화합니다.
        사용자가 없으면 신규 등록, 있으면 갱신합니다.
        """
        user = User(
            user_id=user_id,
            user_nm=user_nm,
            email=email,
            dept_nm=dept_nm,
            emp_no=emp_no,
            ext_system_id=ext_system_id,
            sync_status=SyncStatus.SUCCESS,
            use_yn="Y",
        )
        return self._user_repo.save(user)

    def update_user(
        self,
        user_id: str,
        user_nm: str,
        email: str | None = None,
        dept_nm: str | None = None,
        emp_no: str | None = None,
        use_yn: str = "Y",
    ) -> User:
        """사용자 정보를 수정합니다."""
        user = self._user_repo.find_by_id(user_id)
        if not user:
            raise NotFoundError("사용자", user_id)

        user.user_nm = user_nm
        user.email = email
        user.dept_nm = dept_nm
        user.emp_no = emp_no
        user.use_yn = use_yn
        return self._user_repo.update(user)
