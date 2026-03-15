"""
권한 리포지토리 구현체 모듈
동기/비동기 구현체를 제공합니다.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.domain.permission.entities import ExtPermission, UserExtPermission
from app.domain.permission.repositories import (
    AbstractExtPermissionRepository,
    AbstractUserExtPermissionRepository,
)
from app.infrastructure.orm.permission_models import ExtPermissionORM, UserExtPermissionORM


def _orm_to_ext_permission(orm: ExtPermissionORM) -> ExtPermission:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return ExtPermission(
        ext_permission_id=orm.ext_permission_id,
        permission_cd=orm.permission_cd,
        permission_nm=orm.permission_nm,
        description=orm.description,
        use_yn=orm.use_yn,
        reg_dt=orm.reg_dt,
    )


def _orm_to_user_ext_permission(orm: UserExtPermissionORM) -> UserExtPermission:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return UserExtPermission(
        user_ext_permission_id=orm.user_ext_permission_id,
        user_id=orm.user_id,
        ext_permission_id=orm.ext_permission_id,
        grant_yn=orm.grant_yn,
        grant_dt=orm.grant_dt,
        expire_dt=orm.expire_dt,
        sync_dt=orm.sync_dt,
        reg_dt=orm.reg_dt,
        upd_dt=orm.upd_dt,
    )


# -------------------------------------------------------
# 동기 구현체
# -------------------------------------------------------
class SyncExtPermissionRepository(AbstractExtPermissionRepository):
    """외부 권한 마스터 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all(self, use_yn: str | None = None) -> list[ExtPermission]:
        """외부 권한 마스터 전체 목록을 조회합니다."""
        stmt = select(ExtPermissionORM)
        if use_yn is not None:
            stmt = stmt.where(ExtPermissionORM.use_yn == use_yn)
        stmt = stmt.order_by(ExtPermissionORM.permission_cd)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_ext_permission(r) for r in result]

    def find_by_id(self, ext_permission_id: str) -> ExtPermission | None:
        """외부 권한 ID로 단건 조회합니다."""
        orm = self._session.get(ExtPermissionORM, ext_permission_id)
        return _orm_to_ext_permission(orm) if orm else None

    def find_by_code(self, permission_cd: str) -> ExtPermission | None:
        """권한 코드로 외부 권한을 조회합니다."""
        stmt = select(ExtPermissionORM).where(ExtPermissionORM.permission_cd == permission_cd)
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_ext_permission(orm) if orm else None

    def save(self, permission: ExtPermission) -> ExtPermission:
        """외부 권한 마스터를 저장합니다."""
        now = datetime.now()
        orm = ExtPermissionORM(
            ext_permission_id=permission.ext_permission_id,
            permission_cd=permission.permission_cd,
            permission_nm=permission.permission_nm,
            description=permission.description,
            use_yn=permission.use_yn,
            reg_dt=now,
        )
        self._session.add(orm)
        self._session.flush()
        permission.reg_dt = now
        return permission

    def exists_by_code(self, permission_cd: str) -> bool:
        """권한 코드 존재 여부를 확인합니다."""
        stmt = select(func.count()).where(ExtPermissionORM.permission_cd == permission_cd)
        count = self._session.execute(stmt).scalar()
        return (count or 0) > 0


class SyncUserExtPermissionRepository(AbstractUserExtPermissionRepository):
    """사용자 외부 권한 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all_by_user(self, user_id: str) -> list[UserExtPermission]:
        """사용자 ID로 외부 권한 목록을 조회합니다."""
        stmt = select(UserExtPermissionORM).where(UserExtPermissionORM.user_id == user_id)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_user_ext_permission(r) for r in result]

    def find_by_id(self, user_ext_permission_id: str) -> UserExtPermission | None:
        """사용자 외부 권한 ID로 단건 조회합니다."""
        orm = self._session.get(UserExtPermissionORM, user_ext_permission_id)
        return _orm_to_user_ext_permission(orm) if orm else None

    def find_by_user_and_permission(
        self, user_id: str, ext_permission_id: str
    ) -> UserExtPermission | None:
        """사용자 ID와 외부 권한 ID로 조회합니다."""
        stmt = select(UserExtPermissionORM).where(
            UserExtPermissionORM.user_id == user_id,
            UserExtPermissionORM.ext_permission_id == ext_permission_id,
        )
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_user_ext_permission(orm) if orm else None

    def save(self, user_permission: UserExtPermission) -> UserExtPermission:
        """사용자 외부 권한을 저장합니다."""
        now = datetime.now()
        orm = UserExtPermissionORM(
            user_ext_permission_id=user_permission.user_ext_permission_id,
            user_id=user_permission.user_id,
            ext_permission_id=user_permission.ext_permission_id,
            grant_yn=user_permission.grant_yn,
            grant_dt=now if user_permission.grant_yn == "Y" else None,
            expire_dt=user_permission.expire_dt,
            reg_dt=now,
        )
        self._session.add(orm)
        self._session.flush()
        user_permission.reg_dt = now
        return user_permission

    def update(self, user_permission: UserExtPermission) -> UserExtPermission:
        """사용자 외부 권한을 수정합니다."""
        now = datetime.now()
        orm = self._session.get(UserExtPermissionORM, user_permission.user_ext_permission_id)
        if orm:
            orm.grant_yn = user_permission.grant_yn
            orm.grant_dt = user_permission.grant_dt
            orm.expire_dt = user_permission.expire_dt
            orm.sync_dt = user_permission.sync_dt
            orm.upd_dt = now
            self._session.flush()
        user_permission.upd_dt = now
        return user_permission

    def delete(self, user_ext_permission_id: str) -> None:
        """사용자 외부 권한을 삭제합니다."""
        orm = self._session.get(UserExtPermissionORM, user_ext_permission_id)
        if orm:
            self._session.delete(orm)
            self._session.flush()


# -------------------------------------------------------
# 비동기 구현체
# -------------------------------------------------------
class AsyncExtPermissionRepository(AbstractExtPermissionRepository):
    """외부 권한 마스터 비동기 리포지토리 구현체"""

    def __init__(self, session: AsyncSession):
        self._session = session

    def find_all(self, use_yn: str | None = None) -> list[ExtPermission]:
        raise NotImplementedError("비동기 메서드는 find_all_async를 사용하세요.")

    async def find_all_async(self, use_yn: str | None = None) -> list[ExtPermission]:
        """외부 권한 마스터 전체 목록을 비동기로 조회합니다."""
        stmt = select(ExtPermissionORM)
        if use_yn is not None:
            stmt = stmt.where(ExtPermissionORM.use_yn == use_yn)
        stmt = stmt.order_by(ExtPermissionORM.permission_cd)
        result = await self._session.execute(stmt)
        return [_orm_to_ext_permission(r) for r in result.scalars().all()]

    def find_by_id(self, ext_permission_id: str) -> ExtPermission | None:
        raise NotImplementedError("비동기 메서드는 find_by_id_async를 사용하세요.")

    async def find_by_id_async(self, ext_permission_id: str) -> ExtPermission | None:
        """외부 권한 ID로 비동기 단건 조회합니다."""
        orm = await self._session.get(ExtPermissionORM, ext_permission_id)
        return _orm_to_ext_permission(orm) if orm else None

    def find_by_code(self, permission_cd: str) -> ExtPermission | None:
        raise NotImplementedError("비동기 메서드는 find_by_code_async를 사용하세요.")

    async def find_by_code_async(self, permission_cd: str) -> ExtPermission | None:
        """권한 코드로 비동기 조회합니다."""
        stmt = select(ExtPermissionORM).where(ExtPermissionORM.permission_cd == permission_cd)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return _orm_to_ext_permission(orm) if orm else None

    def save(self, permission: ExtPermission) -> ExtPermission:
        raise NotImplementedError("비동기 메서드는 save_async를 사용하세요.")

    async def save_async(self, permission: ExtPermission) -> ExtPermission:
        """외부 권한 마스터를 비동기로 저장합니다."""
        now = datetime.now()
        orm = ExtPermissionORM(
            ext_permission_id=permission.ext_permission_id,
            permission_cd=permission.permission_cd,
            permission_nm=permission.permission_nm,
            description=permission.description,
            use_yn=permission.use_yn,
            reg_dt=now,
        )
        self._session.add(orm)
        await self._session.flush()
        permission.reg_dt = now
        return permission

    def exists_by_code(self, permission_cd: str) -> bool:
        raise NotImplementedError("비동기 메서드는 exists_by_code_async를 사용하세요.")

    async def exists_by_code_async(self, permission_cd: str) -> bool:
        """권한 코드 존재 여부를 비동기로 확인합니다."""
        stmt = select(func.count()).where(ExtPermissionORM.permission_cd == permission_cd)
        result = await self._session.execute(stmt)
        return (result.scalar() or 0) > 0


class AsyncUserExtPermissionRepository(AbstractUserExtPermissionRepository):
    """사용자 외부 권한 비동기 리포지토리 구현체"""

    def __init__(self, session: AsyncSession):
        self._session = session

    def find_all_by_user(self, user_id: str) -> list[UserExtPermission]:
        raise NotImplementedError("비동기 메서드를 사용하세요.")

    async def find_all_by_user_async(self, user_id: str) -> list[UserExtPermission]:
        """사용자 ID로 외부 권한 목록을 비동기로 조회합니다."""
        stmt = select(UserExtPermissionORM).where(UserExtPermissionORM.user_id == user_id)
        result = await self._session.execute(stmt)
        return [_orm_to_user_ext_permission(r) for r in result.scalars().all()]

    def find_by_id(self, user_ext_permission_id: str) -> UserExtPermission | None:
        raise NotImplementedError("비동기 메서드를 사용하세요.")

    async def find_by_id_async(self, user_ext_permission_id: str) -> UserExtPermission | None:
        """사용자 외부 권한 ID로 비동기 단건 조회합니다."""
        orm = await self._session.get(UserExtPermissionORM, user_ext_permission_id)
        return _orm_to_user_ext_permission(orm) if orm else None

    def find_by_user_and_permission(self, user_id: str, ext_permission_id: str) -> UserExtPermission | None:
        raise NotImplementedError("비동기 메서드를 사용하세요.")

    async def find_by_user_and_permission_async(
        self, user_id: str, ext_permission_id: str
    ) -> UserExtPermission | None:
        """사용자 ID와 외부 권한 ID로 비동기 조회합니다."""
        stmt = select(UserExtPermissionORM).where(
            UserExtPermissionORM.user_id == user_id,
            UserExtPermissionORM.ext_permission_id == ext_permission_id,
        )
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return _orm_to_user_ext_permission(orm) if orm else None

    def save(self, user_permission: UserExtPermission) -> UserExtPermission:
        raise NotImplementedError("비동기 메서드를 사용하세요.")

    async def save_async(self, user_permission: UserExtPermission) -> UserExtPermission:
        """사용자 외부 권한을 비동기로 저장합니다."""
        now = datetime.now()
        orm = UserExtPermissionORM(
            user_ext_permission_id=user_permission.user_ext_permission_id,
            user_id=user_permission.user_id,
            ext_permission_id=user_permission.ext_permission_id,
            grant_yn=user_permission.grant_yn,
            grant_dt=now if user_permission.grant_yn == "Y" else None,
            expire_dt=user_permission.expire_dt,
            reg_dt=now,
        )
        self._session.add(orm)
        await self._session.flush()
        user_permission.reg_dt = now
        return user_permission

    def update(self, user_permission: UserExtPermission) -> UserExtPermission:
        raise NotImplementedError("비동기 메서드를 사용하세요.")

    async def update_async(self, user_permission: UserExtPermission) -> UserExtPermission:
        """사용자 외부 권한을 비동기로 수정합니다."""
        now = datetime.now()
        orm = await self._session.get(UserExtPermissionORM, user_permission.user_ext_permission_id)
        if orm:
            orm.grant_yn = user_permission.grant_yn
            orm.grant_dt = user_permission.grant_dt
            orm.expire_dt = user_permission.expire_dt
            orm.sync_dt = user_permission.sync_dt
            orm.upd_dt = now
            await self._session.flush()
        user_permission.upd_dt = now
        return user_permission

    def delete(self, user_ext_permission_id: str) -> None:
        raise NotImplementedError("비동기 메서드를 사용하세요.")

    async def delete_async(self, user_ext_permission_id: str) -> None:
        """사용자 외부 권한을 비동기로 삭제합니다."""
        orm = await self._session.get(UserExtPermissionORM, user_ext_permission_id)
        if orm:
            await self._session.delete(orm)
            await self._session.flush()
