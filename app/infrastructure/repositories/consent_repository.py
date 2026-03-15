"""
동의 리포지토리 구현체 모듈
동기/비동기 구현체를 제공합니다.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.domain.consent.entities import AgentConsent, AgentConsentValue, ConsentItem, ConsentItemType
from app.domain.consent.repositories import (
    AbstractAgentConsentRepository,
    AbstractAgentConsentValueRepository,
    AbstractConsentItemRepository,
)
from app.infrastructure.orm.consent_models import AgentConsentORM, AgentConsentValueORM, ConsentItemORM


def _orm_to_consent_item(orm: ConsentItemORM) -> ConsentItem:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return ConsentItem(
        consent_item_id=orm.consent_item_id,
        item_nm=orm.item_nm,
        item_desc=orm.item_desc,
        sort_order=orm.sort_order,
        item_type_cd=ConsentItemType(orm.item_type_cd),
        required_yn=orm.required_yn,
        use_yn=orm.use_yn,
        reg_dt=orm.reg_dt,
    )


def _orm_to_agent_consent(orm: AgentConsentORM) -> AgentConsent:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    consent = AgentConsent(
        agent_consent_id=orm.agent_consent_id,
        agent_id=orm.agent_id,
        consent_item_id=orm.consent_item_id,
        user_id=orm.user_id,
        agree_yn=orm.agree_yn,
        agree_dt=orm.agree_dt,
    )
    if orm.values:
        consent.values = [_orm_to_consent_value(v) for v in orm.values]
    return consent


def _orm_to_consent_value(orm: AgentConsentValueORM) -> AgentConsentValue:
    """ORM 모델을 도메인 엔티티로 변환합니다."""
    return AgentConsentValue(
        consent_value_id=orm.consent_value_id,
        agent_consent_id=orm.agent_consent_id,
        text_value=orm.text_value,
        sort_order=orm.sort_order,
        reg_dt=orm.reg_dt,
    )


# -------------------------------------------------------
# 동기 구현체
# -------------------------------------------------------
class SyncConsentItemRepository(AbstractConsentItemRepository):
    """동의 항목 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all(self, use_yn: str | None = None) -> list[ConsentItem]:
        """동의 항목 전체 목록을 조회합니다."""
        stmt = select(ConsentItemORM)
        if use_yn is not None:
            stmt = stmt.where(ConsentItemORM.use_yn == use_yn)
        stmt = stmt.order_by(ConsentItemORM.sort_order, ConsentItemORM.consent_item_id)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_consent_item(r) for r in result]

    def find_by_id(self, consent_item_id: str) -> ConsentItem | None:
        """동의 항목 ID로 단건 조회합니다."""
        orm = self._session.get(ConsentItemORM, consent_item_id)
        return _orm_to_consent_item(orm) if orm else None

    def save(self, item: ConsentItem) -> ConsentItem:
        """동의 항목을 저장합니다."""
        now = datetime.now()
        orm = ConsentItemORM(
            consent_item_id=item.consent_item_id,
            item_nm=item.item_nm,
            item_desc=item.item_desc,
            sort_order=item.sort_order,
            item_type_cd=item.item_type_cd.value,
            required_yn=item.required_yn,
            use_yn=item.use_yn,
            reg_dt=now,
        )
        self._session.add(orm)
        self._session.flush()
        item.reg_dt = now
        return item

    def exists_by_id(self, consent_item_id: str) -> bool:
        """동의 항목 ID 존재 여부를 확인합니다."""
        stmt = select(func.count()).where(ConsentItemORM.consent_item_id == consent_item_id)
        count = self._session.execute(stmt).scalar()
        return (count or 0) > 0


class SyncAgentConsentRepository(AbstractAgentConsentRepository):
    """에이전트 동의 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all_by_agent(self, agent_id: str) -> list[AgentConsent]:
        """에이전트 ID로 동의 내역 목록을 조회합니다."""
        stmt = select(AgentConsentORM).where(AgentConsentORM.agent_id == agent_id)
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_agent_consent(r) for r in result]

    def find_by_id(self, agent_consent_id: str) -> AgentConsent | None:
        """에이전트 동의 ID로 단건 조회합니다."""
        orm = self._session.get(AgentConsentORM, agent_consent_id)
        return _orm_to_agent_consent(orm) if orm else None

    def find_by_agent_and_item(self, agent_id: str, consent_item_id: str) -> AgentConsent | None:
        """에이전트 ID와 동의 항목 ID로 조회합니다."""
        stmt = select(AgentConsentORM).where(
            AgentConsentORM.agent_id == agent_id,
            AgentConsentORM.consent_item_id == consent_item_id,
        )
        orm = self._session.execute(stmt).scalar_one_or_none()
        return _orm_to_agent_consent(orm) if orm else None

    def save(self, consent: AgentConsent) -> AgentConsent:
        """에이전트 동의를 저장합니다."""
        now = datetime.now()
        orm = AgentConsentORM(
            agent_consent_id=consent.agent_consent_id,
            agent_id=consent.agent_id,
            consent_item_id=consent.consent_item_id,
            user_id=consent.user_id,
            agree_yn=consent.agree_yn,
            agree_dt=now if consent.agree_yn else None,
        )
        self._session.add(orm)
        self._session.flush()
        return consent

    def update(self, consent: AgentConsent) -> AgentConsent:
        """에이전트 동의를 수정합니다."""
        now = datetime.now()
        orm = self._session.get(AgentConsentORM, consent.agent_consent_id)
        if orm:
            orm.agree_yn = consent.agree_yn
            orm.agree_dt = now if consent.agree_yn else None
            self._session.flush()
        return consent


class SyncAgentConsentValueRepository(AbstractAgentConsentValueRepository):
    """에이전트 동의 값 동기 리포지토리 구현체"""

    def __init__(self, session: Session):
        self._session = session

    def find_all_by_consent(self, agent_consent_id: str) -> list[AgentConsentValue]:
        """에이전트 동의 ID로 텍스트 값 목록을 조회합니다."""
        stmt = (
            select(AgentConsentValueORM)
            .where(AgentConsentValueORM.agent_consent_id == agent_consent_id)
            .order_by(AgentConsentValueORM.sort_order)
        )
        result = self._session.execute(stmt).scalars().all()
        return [_orm_to_consent_value(r) for r in result]

    def save(self, value: AgentConsentValue) -> AgentConsentValue:
        """에이전트 동의 값을 저장합니다."""
        now = datetime.now()
        orm = AgentConsentValueORM(
            consent_value_id=value.consent_value_id,
            agent_consent_id=value.agent_consent_id,
            text_value=value.text_value,
            sort_order=value.sort_order,
            reg_dt=now,
        )
        self._session.add(orm)
        self._session.flush()
        value.reg_dt = now
        return value

    def delete_by_consent_id(self, agent_consent_id: str) -> None:
        """에이전트 동의 ID에 해당하는 모든 값을 삭제합니다."""
        stmt = select(AgentConsentValueORM).where(
            AgentConsentValueORM.agent_consent_id == agent_consent_id
        )
        rows = self._session.execute(stmt).scalars().all()
        for row in rows:
            self._session.delete(row)
        self._session.flush()
