"""
사용자 리포지토리 구현체 모듈
동기(SyncUserRepository) 및 비동기(AsyncUserRepository) 구현체를 제공합니다.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.domain.user.entities import SyncStatus, User
from app.domain.user.repositories import AbstractUserRepository
from app.infrastructure.orm.user_models import UserORM


def _orm_to_user(orm: UserORM) -> User:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return User(
        user_id=orm.user_id,
        user_nm=orm.user_nm,
        email=orm.email,
        dept_nm=orm.dept_nm,
        emp_no=orm.emp_no,
        ext_system_id=orm.ext_system_id,
        sync_status=SyncStatus(orm.sync_status),
        sync_dt=orm.sync_dt,
        use_yn=orm.use_yn,
        reg_dt=orm.reg_dt,
        upd_dt=orm.upd_dt,
    )


# -------------------------------------------------------
# 동기 구현체
# -------------------------------------------------------
class SyncUserRepository(AbstractUserRepository):
    """사용자 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all(
        self,
        use_yn: str | None = None,
        sync_status: SyncStatus | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """사용자 목록을 조회합니다."""
        stmt = select(UserORM)
        if use_yn is not None:
            stmt = stmt.where(UserORM.use_yn == use_yn)
        if sync_status is not None:
            stmt = stmt.where(UserORM.sync_status == sync_status.value)

        # 전체 건수 조회
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self._session.execute(count_stmt).scalar() or 0

        # 목록 조회 (페이징)
        stmt = stmt.order_by(UserORM.user_id).offset(offset).limit(limit)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_user(r) for r in result], total

    def find_by_id(self, user_id: str) -> User | None:
        """사용자 ID로 단건 조회합니다."""
        orm = self._session.get(UserORM, user_id)
        return _orm_to_user(orm) if orm else None

    def find_by_email(self, email: str) -> User | None:
        """이메일로 사용자를 조회합니다."""
        stmt = select(UserORM).where(UserORM.email == email)
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_user(orm) if orm else None

    def save(self, user: User) -> User:
        """사용자를 저장(등록/갱신)합니다. (UPSERT)"""
        now = datetime.now()
        existing = self._session.get(UserORM, user.user_id)
        if existing:
            # 기존 데이터 갱신 (동기화)
            existing.user_nm = user.user_nm
            existing.email = user.email
            existing.dept_nm = user.dept_nm
            existing.emp_no = user.emp_no
            existing.ext_system_id = user.ext_system_id
            existing.sync_status = user.sync_status.value
            existing.sync_dt = now
            existing.upd_dt = now
            self._session.flush()
            user.sync_dt = now
            user.upd_dt = now
        else:
            # 신규 등록
            orm = UserORM(
                user_id=user.user_id,
                user_nm=user.user_nm,
                email=user.email,
                dept_nm=user.dept_nm,
                emp_no=user.emp_no,
                ext_system_id=user.ext_system_id,
                sync_status=user.sync_status.value,
                sync_dt=now,
                use_yn=user.use_yn,
                reg_dt=now,
                upd_dt=None,
            )
            self._session.add(orm)
            self._session.flush()
            user.reg_dt = now
            user.sync_dt = now
        return user

    def update(self, user: User) -> User:
        """사용자 정보를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(UserORM, user.user_id)
        if orm:
            orm.user_nm = user.user_nm
            orm.email = user.email
            orm.dept_nm = user.dept_nm
            orm.emp_no = user.emp_no
            orm.use_yn = user.use_yn
            orm.upd_dt = now
            self._session.flush()
        user.upd_dt = now
        return user

    def exists_by_id(self, user_id: str) -> bool:
        """사용자 ID 존재 여부를 확인합니다."""
        stmt = select(func.count()).where(UserORM.user_id == user_id)
        count = self._session.execute(stmt).scalar()
        return (count or 0) > 0


# -------------------------------------------------------
# 비동기 구현체
# -------------------------------------------------------
class AsyncUserRepository(AbstractUserRepository):
    """사용자 비동기 리포지토리 구현체"""

    def __init__(self, session: AsyncSession):
        self._session = session

    def find_all(self, **kwargs) -> tuple[list[User], int]:
        raise NotImplementedError("비동기 메서드는 find_all_async를 사용하세요.")

    async def find_all_async(
        self,
        use_yn: str | None = None,
        sync_status: SyncStatus | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """사용자 목록을 비동기로 조회합니다."""
        stmt = select(UserORM)
        if use_yn is not None:
            stmt = stmt.where(UserORM.use_yn == use_yn)
        if sync_status is not None:
            stmt = stmt.where(UserORM.sync_status == sync_status.value)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self._session.execute(count_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.order_by(UserORM.user_id).offset(offset).limit(limit)
        result = await self._session.execute(stmt)
        return [_orm_to_user(r) for r in result.scalars().all()], total

    def find_by_id(self, user_id: str) -> User | None:
        raise NotImplementedError("비동기 메서드는 find_by_id_async를 사용하세요.")

    async def find_by_id_async(self, user_id: str) -> User | None:
        """사용자 ID로 비동기 단건 조회합니다."""
        orm = await self._session.get(UserORM, user_id)
        return _orm_to_user(orm) if orm else None

    def find_by_email(self, email: str) -> User | None:
        raise NotImplementedError("비동기 메서드는 find_by_email_async를 사용하세요.")

    async def find_by_email_async(self, email: str) -> User | None:
        """이메일로 사용자를 비동기로 조회합니다."""
        stmt = select(UserORM).where(UserORM.email == email)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return _orm_to_user(orm) if orm else None

    def save(self, user: User) -> User:
        raise NotImplementedError("비동기 메서드는 save_async를 사용하세요.")

    async def save_async(self, user: User) -> User:
        """사용자를 비동기로 저장(등록/갱신)합니다."""
        now = datetime.now()
        existing = await self._session.get(UserORM, user.user_id)
        if existing:
            existing.user_nm = user.user_nm
            existing.email = user.email
            existing.dept_nm = user.dept_nm
            existing.emp_no = user.emp_no
            existing.ext_system_id = user.ext_system_id
            existing.sync_status = user.sync_status.value
            existing.sync_dt = now
            existing.upd_dt = now
            await self._session.flush()
        else:
            orm = UserORM(
                user_id=user.user_id,
                user_nm=user.user_nm,
                email=user.email,
                dept_nm=user.dept_nm,
                emp_no=user.emp_no,
                ext_system_id=user.ext_system_id,
                sync_status=user.sync_status.value,
                sync_dt=now,
                use_yn=user.use_yn,
                reg_dt=now,
            )
            self._session.add(orm)
            await self._session.flush()
        return user

    def update(self, user: User) -> User:
        raise NotImplementedError("비동기 메서드는 update_async를 사용하세요.")

    async def update_async(self, user: User) -> User:
        """사용자 정보를 비동기로 수정합니다."""
        now = datetime.now()
        orm = await self._session.get(UserORM, user.user_id)
        if orm:
            orm.user_nm = user.user_nm
            orm.email = user.email
            orm.dept_nm = user.dept_nm
            orm.emp_no = user.emp_no
            orm.use_yn = user.use_yn
            orm.upd_dt = now
            await self._session.flush()
        user.upd_dt = now
        return user

    def exists_by_id(self, user_id: str) -> bool:
        raise NotImplementedError("비동기 메서드는 exists_by_id_async를 사용하세요.")

    async def exists_by_id_async(self, user_id: str) -> bool:
        """사용자 ID 존재 여부를 비동기로 확인합니다."""
        stmt = select(func.count()).where(UserORM.user_id == user_id)
        result = await self._session.execute(stmt)
        return (result.scalar() or 0) > 0
