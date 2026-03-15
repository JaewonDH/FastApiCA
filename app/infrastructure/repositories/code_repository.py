"""
코드 리포지토리 구현체 모듈
동기(SyncCodeGroupRepository, SyncCodeDetailRepository) 및
비동기(AsyncCodeGroupRepository, AsyncCodeDetailRepository) 구현체를 제공합니다.
"""
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.domain.code.entities import CodeDetail, CodeGroup
from app.domain.code.repositories import AbstractCodeDetailRepository, AbstractCodeGroupRepository
from app.infrastructure.orm.code_models import CodeDetailORM, CodeGroupORM


def _orm_to_code_group(orm: CodeGroupORM, include_details: bool = False) -> CodeGroup:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    entity = CodeGroup(
        group_cd=orm.group_cd,
        group_nm=orm.group_nm,
        group_desc=orm.group_desc,
        use_yn=orm.use_yn,
        reg_dt=orm.reg_dt,
        reg_user_id=orm.reg_user_id,
        upd_dt=orm.upd_dt,
        upd_user_id=orm.upd_user_id,
    )
    if include_details:
        entity.details = [_orm_to_code_detail(d) for d in orm.details]
    return entity


def _orm_to_code_detail(orm: CodeDetailORM) -> CodeDetail:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return CodeDetail(
        group_cd=orm.group_cd,
        code_val=orm.code_val,
        code_nm=orm.code_nm,
        code_desc=orm.code_desc,
        sort_order=orm.sort_order,
        use_yn=orm.use_yn,
        reg_dt=orm.reg_dt,
        reg_user_id=orm.reg_user_id,
        upd_dt=orm.upd_dt,
        upd_user_id=orm.upd_user_id,
    )


# -------------------------------------------------------
# 동기 구현체
# -------------------------------------------------------
class SyncCodeGroupRepository(AbstractCodeGroupRepository):
    """코드 그룹 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all(self, use_yn: str | None = None) -> list[CodeGroup]:
        """코드 그룹 전체 목록을 조회합니다."""
        stmt = select(CodeGroupORM)
        if use_yn is not None:
            stmt = stmt.where(CodeGroupORM.use_yn == use_yn)
        stmt = stmt.order_by(CodeGroupORM.group_cd)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_code_group(r) for r in result]

    def find_by_id(self, group_cd: str) -> CodeGroup | None:
        """코드 그룹 코드로 단건 조회합니다."""
        orm = self._session.get(CodeGroupORM, group_cd)
        return _orm_to_code_group(orm, include_details=True) if orm else None

    def save(self, code_group: CodeGroup) -> CodeGroup:
        """코드 그룹을 저장(등록)합니다."""
        now = datetime.now()
        orm = CodeGroupORM(
            group_cd=code_group.group_cd,
            group_nm=code_group.group_nm,
            group_desc=code_group.group_desc,
            use_yn=code_group.use_yn,
            reg_dt=now,
            reg_user_id=code_group.reg_user_id,
            upd_dt=None,
            upd_user_id=None,
        )
        self._session.add(orm)
        self._session.flush()
        code_group.reg_dt = now
        return code_group

    def update(self, code_group: CodeGroup) -> CodeGroup:
        """코드 그룹 정보를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(CodeGroupORM, code_group.group_cd)
        if orm:
            orm.group_nm = code_group.group_nm
            orm.group_desc = code_group.group_desc
            orm.use_yn = code_group.use_yn
            orm.upd_dt = now
            orm.upd_user_id = code_group.upd_user_id
            self._session.flush()
        code_group.upd_dt = now
        return code_group

    def exists_by_id(self, group_cd: str) -> bool:
        """코드 그룹 코드 존재 여부를 확인합니다."""
        stmt = select(func.count()).where(CodeGroupORM.group_cd == group_cd)
        count = self._session.execute(stmt).scalar()
        return (count or 0) > 0


class SyncCodeDetailRepository(AbstractCodeDetailRepository):
    """코드 상세 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all_by_group(self, group_cd: str, use_yn: str | None = None) -> list[CodeDetail]:
        """그룹 코드에 속한 코드 상세 목록을 조회합니다."""
        stmt = select(CodeDetailORM).where(CodeDetailORM.group_cd == group_cd)
        if use_yn is not None:
            stmt = stmt.where(CodeDetailORM.use_yn == use_yn)
        stmt = stmt.order_by(CodeDetailORM.sort_order, CodeDetailORM.code_val)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_code_detail(r) for r in result]

    def find_by_id(self, group_cd: str, code_val: str) -> CodeDetail | None:
        """복합 PK로 코드 상세를 단건 조회합니다."""
        orm = self._session.get(CodeDetailORM, (group_cd, code_val))
        return _orm_to_code_detail(orm) if orm else None

    def save(self, code_detail: CodeDetail) -> CodeDetail:
        """코드 상세를 저장(등록)합니다."""
        now = datetime.now()
        orm = CodeDetailORM(
            group_cd=code_detail.group_cd,
            code_val=code_detail.code_val,
            code_nm=code_detail.code_nm,
            code_desc=code_detail.code_desc,
            sort_order=code_detail.sort_order,
            use_yn=code_detail.use_yn,
            reg_dt=now,
            reg_user_id=code_detail.reg_user_id,
            upd_dt=None,
            upd_user_id=None,
        )
        self._session.add(orm)
        self._session.flush()
        code_detail.reg_dt = now
        return code_detail

    def update(self, code_detail: CodeDetail) -> CodeDetail:
        """코드 상세 정보를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(CodeDetailORM, (code_detail.group_cd, code_detail.code_val))
        if orm:
            orm.code_nm = code_detail.code_nm
            orm.code_desc = code_detail.code_desc
            orm.sort_order = code_detail.sort_order
            orm.use_yn = code_detail.use_yn
            orm.upd_dt = now
            orm.upd_user_id = code_detail.upd_user_id
            self._session.flush()
        code_detail.upd_dt = now
        return code_detail

    def exists_by_id(self, group_cd: str, code_val: str) -> bool:
        """코드 상세 존재 여부를 확인합니다."""
        stmt = select(func.count()).where(
            CodeDetailORM.group_cd == group_cd,
            CodeDetailORM.code_val == code_val,
        )
        count = self._session.execute(stmt).scalar()
        return (count or 0) > 0


# -------------------------------------------------------
# 비동기 구현체
# -------------------------------------------------------
class AsyncCodeGroupRepository(AbstractCodeGroupRepository):
    """코드 그룹 비동기 리포지토리 구현체"""

    def __init__(self, session: AsyncSession):
        self._session = session

    def find_all(self, use_yn: str | None = None) -> list[CodeGroup]:
        raise NotImplementedError("비동기 메서드는 find_all_async를 사용하세요.")

    async def find_all_async(self, use_yn: str | None = None) -> list[CodeGroup]:
        """코드 그룹 전체 목록을 비동기로 조회합니다."""
        stmt = select(CodeGroupORM)
        if use_yn is not None:
            stmt = stmt.where(CodeGroupORM.use_yn == use_yn)
        stmt = stmt.order_by(CodeGroupORM.group_cd)
        result = await self._session.execute(stmt)
        return [_orm_to_code_group(r) for r in result.scalars().all()]

    def find_by_id(self, group_cd: str) -> CodeGroup | None:
        raise NotImplementedError("비동기 메서드는 find_by_id_async를 사용하세요.")

    async def find_by_id_async(self, group_cd: str) -> CodeGroup | None:
        """코드 그룹 코드로 단건 비동기 조회합니다."""
        orm = await self._session.get(CodeGroupORM, group_cd)
        return _orm_to_code_group(orm, include_details=True) if orm else None

    def save(self, code_group: CodeGroup) -> CodeGroup:
        raise NotImplementedError("비동기 메서드는 save_async를 사용하세요.")

    async def save_async(self, code_group: CodeGroup) -> CodeGroup:
        """코드 그룹을 비동기로 저장합니다."""
        now = datetime.now()
        orm = CodeGroupORM(
            group_cd=code_group.group_cd,
            group_nm=code_group.group_nm,
            group_desc=code_group.group_desc,
            use_yn=code_group.use_yn,
            reg_dt=now,
            reg_user_id=code_group.reg_user_id,
        )
        self._session.add(orm)
        await self._session.flush()
        code_group.reg_dt = now
        return code_group

    def update(self, code_group: CodeGroup) -> CodeGroup:
        raise NotImplementedError("비동기 메서드는 update_async를 사용하세요.")

    async def update_async(self, code_group: CodeGroup) -> CodeGroup:
        """코드 그룹 정보를 비동기로 수정합니다."""
        now = datetime.now()
        orm = await self._session.get(CodeGroupORM, code_group.group_cd)
        if orm:
            orm.group_nm = code_group.group_nm
            orm.group_desc = code_group.group_desc
            orm.use_yn = code_group.use_yn
            orm.upd_dt = now
            orm.upd_user_id = code_group.upd_user_id
            await self._session.flush()
        code_group.upd_dt = now
        return code_group

    def exists_by_id(self, group_cd: str) -> bool:
        raise NotImplementedError("비동기 메서드는 exists_by_id_async를 사용하세요.")

    async def exists_by_id_async(self, group_cd: str) -> bool:
        """코드 그룹 코드 존재 여부를 비동기로 확인합니다."""
        stmt = select(func.count()).where(CodeGroupORM.group_cd == group_cd)
        result = await self._session.execute(stmt)
        return (result.scalar() or 0) > 0


class AsyncCodeDetailRepository(AbstractCodeDetailRepository):
    """코드 상세 비동기 리포지토리 구현체"""

    def __init__(self, session: AsyncSession):
        self._session = session

    def find_all_by_group(self, group_cd: str, use_yn: str | None = None) -> list[CodeDetail]:
        raise NotImplementedError("비동기 메서드는 find_all_by_group_async를 사용하세요.")

    async def find_all_by_group_async(self, group_cd: str, use_yn: str | None = None) -> list[CodeDetail]:
        """그룹 코드에 속한 코드 상세 목록을 비동기로 조회합니다."""
        stmt = select(CodeDetailORM).where(CodeDetailORM.group_cd == group_cd)
        if use_yn is not None:
            stmt = stmt.where(CodeDetailORM.use_yn == use_yn)
        stmt = stmt.order_by(CodeDetailORM.sort_order, CodeDetailORM.code_val)
        result = await self._session.execute(stmt)
        return [_orm_to_code_detail(r) for r in result.scalars().all()]

    def find_by_id(self, group_cd: str, code_val: str) -> CodeDetail | None:
        raise NotImplementedError("비동기 메서드는 find_by_id_async를 사용하세요.")

    async def find_by_id_async(self, group_cd: str, code_val: str) -> CodeDetail | None:
        """복합 PK로 코드 상세를 비동기로 단건 조회합니다."""
        orm = await self._session.get(CodeDetailORM, (group_cd, code_val))
        return _orm_to_code_detail(orm) if orm else None

    def save(self, code_detail: CodeDetail) -> CodeDetail:
        raise NotImplementedError("비동기 메서드는 save_async를 사용하세요.")

    async def save_async(self, code_detail: CodeDetail) -> CodeDetail:
        """코드 상세를 비동기로 저장합니다."""
        now = datetime.now()
        orm = CodeDetailORM(
            group_cd=code_detail.group_cd,
            code_val=code_detail.code_val,
            code_nm=code_detail.code_nm,
            code_desc=code_detail.code_desc,
            sort_order=code_detail.sort_order,
            use_yn=code_detail.use_yn,
            reg_dt=now,
            reg_user_id=code_detail.reg_user_id,
        )
        self._session.add(orm)
        await self._session.flush()
        code_detail.reg_dt = now
        return code_detail

    def update(self, code_detail: CodeDetail) -> CodeDetail:
        raise NotImplementedError("비동기 메서드는 update_async를 사용하세요.")

    async def update_async(self, code_detail: CodeDetail) -> CodeDetail:
        """코드 상세 정보를 비동기로 수정합니다."""
        now = datetime.now()
        orm = await self._session.get(CodeDetailORM, (code_detail.group_cd, code_detail.code_val))
        if orm:
            orm.code_nm = code_detail.code_nm
            orm.code_desc = code_detail.code_desc
            orm.sort_order = code_detail.sort_order
            orm.use_yn = code_detail.use_yn
            orm.upd_dt = now
            orm.upd_user_id = code_detail.upd_user_id
            await self._session.flush()
        code_detail.upd_dt = now
        return code_detail

    def exists_by_id(self, group_cd: str, code_val: str) -> bool:
        raise NotImplementedError("비동기 메서드는 exists_by_id_async를 사용하세요.")

    async def exists_by_id_async(self, group_cd: str, code_val: str) -> bool:
        """코드 상세 존재 여부를 비동기로 확인합니다."""
        stmt = select(func.count()).where(
            CodeDetailORM.group_cd == group_cd,
            CodeDetailORM.code_val == code_val,
        )
        result = await self._session.execute(stmt)
        return (result.scalar() or 0) > 0
