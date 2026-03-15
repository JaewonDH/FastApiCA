# Agent System API

FastAPI + SQLAlchemy + Oracle DB 기반의 Agent 관리 백엔드 서비스입니다.
**클린 아키텍처(Clean Architecture)** 원칙과 **도메인 주도 설계(DDD)** 방식으로 구성되어 있습니다.

---

## 기술 스택

| 항목 | 버전 |
|------|------|
| Python | 3.12 |
| FastAPI | ≥ 0.111.0 |
| SQLAlchemy | ≥ 2.0.0 |
| python-oracledb | ≥ 2.0.0 |
| Pydantic | ≥ 2.7.0 |
| pydantic-settings | ≥ 2.2.0 |
| Oracle DB | 23c Free (FREEPDB1) |

---

## 실행 방법

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. 환경 변수 확인 (.env)
DB_HOST=localhost
DB_PORT=1521
DB_SERVICE=FREEPDB1
DB_USERNAME=myuser
DB_PASSWORD=mypassword

# 3. 서버 실행
python main.py
# 또는
uvicorn main:app --reload --port 8000
```

- Swagger UI : http://localhost:8000/docs
- ReDoc      : http://localhost:8000/redoc

---

## 프로젝트 디렉토리 구조

```
FastApiCA/
├── main.py                          # 앱 진입점 (FastAPI 인스턴스 생성, 미들웨어, 라우터 등록)
├── requirements.txt
├── .env                             # 환경 변수 (DB 접속 정보 등)
│
└── app/
    ├── core/                        # 공통 인프라 설정
    │   ├── config.py                # pydantic-settings 기반 환경 설정
    │   ├── database.py              # 동기/비동기 DB 엔진 & 세션 팩토리
    │   └── exceptions.py            # 도메인 예외 클래스 & FastAPI 핸들러
    │
    ├── domain/                      # ① 도메인 레이어 (최내부 - 인프라 의존 없음)
    │   ├── agent/
    │   │   ├── entities.py          # Agent, AgentMember 도메인 엔티티 (dataclass)
    │   │   ├── repositories.py      # 리포지토리 인터페이스 (ABC)
    │   │   └── unit_of_work.py      # Unit of Work 인터페이스 (ABC)
    │   ├── approval/
    │   │   ├── entities.py          # ApprovalRequest, AgentHistory 엔티티
    │   │   └── repositories.py
    │   ├── code/
    │   │   ├── entities.py          # CodeGroup, CodeDetail 엔티티
    │   │   └── repositories.py
    │   ├── consent/
    │   │   ├── entities.py          # ConsentItem, AgentConsent 엔티티
    │   │   └── repositories.py
    │   ├── permission/
    │   │   ├── entities.py          # ExtPermission, UserExtPermission 엔티티
    │   │   └── repositories.py
    │   └── user/
    │       ├── entities.py          # User 엔티티
    │       └── repositories.py
    │
    ├── application/                 # ② 애플리케이션 레이어 (유즈케이스 / 비즈니스 로직)
    │   ├── agent/services.py        # AgentService (create_agent: UoW 사용)
    │   ├── approval/services.py     # ApprovalService
    │   ├── code/services.py         # CodeService
    │   ├── consent/services.py      # ConsentService
    │   ├── permission/services.py   # PermissionService
    │   └── user/services.py         # UserService
    │
    ├── infrastructure/              # ③ 인프라 레이어 (DB, ORM, 구현체)
    │   ├── orm/
    │   │   ├── base.py              # DeclarativeBase, TimestampMixin, AuditMixin
    │   │   ├── agent_models.py      # AgentORM, AgentMemberORM, AgentSystemAccessORM
    │   │   ├── approval_models.py   # ApprovalRequestORM, AgentHistoryORM
    │   │   ├── code_models.py       # CodeGroupORM, CodeDetailORM
    │   │   ├── consent_models.py    # ConsentItemORM, AgentConsentORM, AgentConsentValueORM
    │   │   ├── permission_models.py # ExtPermissionORM, UserExtPermissionORM
    │   │   └── user_models.py       # UserORM
    │   ├── repositories/            # 리포지토리 구현체 (Sync* / Async* 클래스)
    │   │   ├── agent_repository.py
    │   │   ├── approval_repository.py
    │   │   ├── code_repository.py
    │   │   ├── consent_repository.py
    │   │   ├── permission_repository.py
    │   │   └── user_repository.py
    │   └── unit_of_work/
    │       └── agent_uow.py         # SyncAgentUnitOfWork 구현체
    │
    └── presentation/                # ④ 프레젠테이션 레이어 (HTTP API)
        └── api/v1/
            ├── router.py            # 도메인별 라우터 통합 (/api/v1)
            ├── agent/
            │   ├── router.py        # /api/v1/agents 엔드포인트
            │   └── schemas.py       # Pydantic 요청/응답 스키마
            ├── approval/
            ├── code/
            ├── consent/
            ├── permission/
            └── user/
```

---

## 클린 아키텍처 구조

```
┌─────────────────────────────────────────────────────────────┐
│                  ④ Presentation Layer                        │
│         FastAPI Router  ·  Pydantic Schema                  │
│                  (HTTP 요청/응답 변환)                        │
├─────────────────────────────────────────────────────────────┤
│                  ③ Application Layer                         │
│              Service  ·  Unit of Work                       │
│            (비즈니스 유즈케이스 / 트랜잭션 경계)              │
├─────────────────────────────────────────────────────────────┤
│                  ② Domain Layer                              │
│        Entity(dataclass)  ·  Repository Interface(ABC)      │
│           Unit of Work Interface(ABC)                       │
│        (핵심 비즈니스 규칙 - 인프라 의존 없음)               │
├─────────────────────────────────────────────────────────────┤
│                  ① Infrastructure Layer                      │
│   SQLAlchemy ORM Model  ·  Repository Impl  ·  UoW Impl    │
│            (DB 접근 - 외부 시스템 연동)                      │
└─────────────────────────────────────────────────────────────┘
```

### 의존성 방향 규칙

```
Presentation → Application → Domain ← Infrastructure
```

- **Domain** 은 어떤 레이어에도 의존하지 않습니다.
- **Infrastructure** 는 Domain 인터페이스를 구현하지만, Application/Presentation 을 모릅니다.
- **Application** 은 Domain 인터페이스만 사용하고 SQLAlchemy 를 직접 import 하지 않습니다.
- **Presentation** 은 Application 서비스만 호출하고 ORM 모델을 직접 다루지 않습니다.

---

## 레이어별 상세 설명

### ① Domain Layer — `app/domain/`

순수 Python 으로만 작성되며, SQLAlchemy 등 외부 라이브러리에 의존하지 않습니다.

#### 엔티티 (Entities)

`dataclass` 로 정의된 비즈니스 객체입니다.

```python
# app/domain/agent/entities.py
@dataclass
class Agent:
    agent_id: str              # UUID
    agent_nm: str
    owner_user_id: str
    agent_status_cd: AgentStatus = AgentStatus.PENDING
    del_yn: str = "N"
    ...

class AgentStatus(str, Enum):
    PENDING        = "PENDING"
    REJECTED       = "REJECTED"
    DEV            = "DEV"
    OPEN           = "OPEN"
    DELETE_PENDING = "DELETE_PENDING"
```

#### 리포지토리 인터페이스 (Repository Interface)

`ABC` 로 정의된 추상 인터페이스입니다. 구현체는 Infrastructure 레이어에 있습니다.

```python
# app/domain/agent/repositories.py
class AbstractAgentRepository(ABC):
    @abstractmethod
    def find_by_id(self, agent_id: str) -> Agent | None: ...

    @abstractmethod
    def save(self, agent: Agent) -> Agent: ...

    @abstractmethod
    def update(self, agent: Agent) -> Agent: ...
```

#### Unit of Work 인터페이스

여러 리포지토리를 하나의 트랜잭션으로 묶기 위한 추상 인터페이스입니다.

```python
# app/domain/agent/unit_of_work.py
class AbstractAgentUnitOfWork(ABC):
    agent_repo: AbstractAgentRepository
    member_repo: AbstractAgentMemberRepository
    user_repo: AbstractUserRepository

    def __exit__(self, exc_type, ...):
        if exc_type:
            self.rollback()   # 예외 시 자동 롤백

    @abstractmethod
    def commit(self) -> None: ...

    @abstractmethod
    def rollback(self) -> None: ...
```

---

### ② Application Layer — `app/application/`

도메인 엔티티와 리포지토리 인터페이스만 사용합니다. SQLAlchemy Session 을 직접 다루지 않습니다.

#### 트랜잭션 전략

| 유즈케이스 | 트랜잭션 주체 | 이유 |
|-----------|------------|------|
| `create_agent` | **서비스 (Unit of Work)** | TB_AGENT + TB_AGENT_MEMBER 두 테이블을 원자적으로 처리 |
| 그 외 단순 조회·수정 | **`get_db()` (HTTP 요청 레벨)** | 단일 리포지토리 작업 |

```python
# app/application/agent/services.py
def create_agent(self, ...) -> Agent:
    with self._uow:                          # 트랜잭션 시작
        saved_agent = self._uow.agent_repo.save(agent)   # flush
        self._uow.member_repo.save(member)               # flush
        self._uow.commit()                               # 명시적 commit
    return saved_agent
    # 예외 발생 시 __exit__ → uow.rollback() 자동 호출
```

---

### ③ Infrastructure Layer — `app/infrastructure/`

#### ORM 모델 (`app/infrastructure/orm/`)

SQLAlchemy 2.0 `Mapped` / `mapped_column` 방식으로 정의합니다.

```python
# app/infrastructure/orm/agent_models.py
class AgentORM(Base):
    __tablename__ = "TB_AGENT"

    agent_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    agent_nm: Mapped[str] = mapped_column(String(200), nullable=False)
    agent_status_cd: Mapped[str] = mapped_column(String(20), default="PENDING")
    ...
```

공통 믹스인으로 반복 컬럼을 제거합니다.

```python
# app/infrastructure/orm/base.py
class TimestampMixin:             # reg_dt, upd_dt
class AuditMixin(TimestampMixin): # reg_dt, upd_dt, reg_user_id, upd_user_id
```

#### 리포지토리 구현체 (`app/infrastructure/repositories/`)

동기(`Sync*`) / 비동기(`Async*`) 구현체를 각각 제공합니다.

```python
class SyncAgentRepository(AbstractAgentRepository):
    def __init__(self, session: Session): ...

class AsyncAgentRepository(AbstractAgentRepository):
    def __init__(self, session: AsyncSession): ...
```

#### Unit of Work 구현체 (`app/infrastructure/unit_of_work/`)

```python
# app/infrastructure/unit_of_work/agent_uow.py
class SyncAgentUnitOfWork(AbstractAgentUnitOfWork):
    def __init__(self, session: Session):
        # 세 리포지토리가 동일한 session 공유 → 같은 트랜잭션 보장
        self.agent_repo  = SyncAgentRepository(session)
        self.member_repo = SyncAgentMemberRepository(session)
        self.user_repo   = SyncUserRepository(session)

    def commit(self)   -> None: self._session.commit()
    def rollback(self) -> None: self._session.rollback()
```

---

### ④ Presentation Layer — `app/presentation/`

#### Pydantic 스키마

요청(`*Request`) / 응답(`*Response`) 를 분리합니다.
공통 응답 래퍼로 일관된 API 응답 형식을 보장합니다.

```python
# 공통 단건 응답
class ResponseModel(BaseModel, Generic[T]):
    success: bool = True
    data: T | None = None
    message: str = "요청이 성공적으로 처리되었습니다."

# 공통 페이징 응답
class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    data: list[T] = []
    total: int = 0
    offset: int = 0
    limit: int = 20
```

#### 의존성 주입 패턴

라우터 팩토리 함수에서 서비스와 리포지토리를 조립합니다.

```python
def get_agent_service(db: Session = Depends(get_db)) -> AgentService:
    return AgentService(
        uow=SyncAgentUnitOfWork(db),           # create_agent 전용 UoW
        agent_repo=SyncAgentRepository(db),    # 단순 조회·수정용
        member_repo=SyncAgentMemberRepository(db),
        user_repo=SyncUserRepository(db),
    )
```

---

## DB 세션 관리 (`app/core/database.py`)

동기/비동기 세션을 모두 지원합니다.

```python
# 동기 세션 (FastAPI Depends)
def get_db() -> Generator[Session, None, None]:
    db = SyncSessionLocal()
    try:
        yield db
        db.commit()     # 정상 반환 시 commit (단순 서비스용)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# 비동기 세션 (FastAPI Depends)
async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

> **Note**: `create_agent` 처럼 UoW 에서 명시적 `commit()` 을 호출한 경우,
> `get_db()` 의 자동 commit 은 빈 트랜잭션에 대한 commit 으로 무해합니다.

---

## DB 테이블 구조

| 테이블 | 설명 | PK 생성 방식 |
|-------|------|------------|
| `TB_USER_SYNC` | 사용자 동기화 | 외부 시스템 제공 ID |
| `TB_AGENT_SYSTEM_ACCESS` | Agent 시스템 접근 권한 | `SEQ_ACCESS_ID` |
| `TB_CODE_GROUP` | 공통 코드 그룹 마스터 | 코드 문자열 |
| `TB_CODE_DETAIL` | 공통 코드 상세 | 복합 PK (group_cd + code_val) |
| `TB_AGENT` | Agent 카드 | `uuid4()` (Python 생성) |
| `TB_AGENT_MEMBER` | Agent 구성원 권한 | `SEQ_AGENT_MEMBER_ID` |
| `TB_CONSENT_ITEM` | 동의 항목 마스터 | `uuid4()` |
| `TB_AGENT_CONSENT` | Agent 동의 내역 | `uuid4()` |
| `TB_AGENT_CONSENT_VALUE` | TEXT 타입 동의 입력값 | `uuid4()` |
| `TB_APPROVAL_REQUEST` | 승인 요청 | `SEQ_APPROVAL_REQ_ID` |
| `TB_AGENT_HISTORY` | Agent 변경 이력 | `SEQ_HISTORY_ID` |
| `TB_EXT_PERMISSION` | 외부 권한 마스터 | `uuid4()` |
| `TB_USER_EXT_PERMISSION` | 사용자-외부권한 매핑 | `uuid4()` |

### 코드 테이블 관리 기준

| 구분 | 관리 방식 | 대상 |
|-----|---------|------|
| `TB_CODE_GROUP / DETAIL` 사용 | UI 드롭다운·라벨에 직접 노출, 운영 중 코드 추가 가능 | `AGENT_STATUS_CD`, `ROLE_CD`, `REQ_TYPE_CD`, `REQ_STATUS_CD`, `GROUP1_CD`, `GROUP2_CD` |
| `CHECK` 제약만 사용 | Y/N 이진 플래그, 내부 처리 코드, Enum 으로 충분 | `USE_YN`, `DEL_YN`, `SYNC_STATUS`, `CHANGE_TYPE_CD` |

---

## API 엔드포인트 목록

### 공통 코드 `/api/v1/codes`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/groups` | 코드 그룹 목록 조회 |
| GET | `/groups/{group_cd}` | 코드 그룹 상세 (하위 코드 포함) |
| POST | `/groups` | 코드 그룹 등록 |
| PUT | `/groups/{group_cd}` | 코드 그룹 수정 |
| GET | `/groups/{group_cd}/details` | 코드 상세 목록 조회 |
| POST | `/groups/{group_cd}/details` | 코드 상세 등록 |
| PUT | `/groups/{group_cd}/details/{code_val}` | 코드 상세 수정 |

### 사용자 `/api/v1/users`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/` | 사용자 목록 (페이징) |
| GET | `/{user_id}` | 사용자 상세 |
| POST | `/sync` | 외부 시스템 사용자 동기화 (UPSERT) |
| PUT | `/{user_id}` | 사용자 정보 수정 |

### Agent `/api/v1/agents`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/` | Agent 목록 (상태 필터, 페이징) |
| GET | `/{agent_id}` | Agent 상세 |
| POST | `/` | Agent 등록 신청 (PENDING, **Unit of Work 트랜잭션**) |
| PUT | `/{agent_id}` | Agent 정보 수정 |
| DELETE | `/{agent_id}` | Agent 삭제 요청 (→ DELETE_PENDING) |
| GET | `/{agent_id}/members` | Agent 구성원 목록 |
| POST | `/{agent_id}/members` | Agent 구성원 추가 |
| DELETE | `/{agent_id}/members/{member_id}` | Agent 구성원 제거 (소프트 삭제) |

### 동의 `/api/v1/consents`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/items` | 동의 항목 목록 |
| POST | `/items` | 동의 항목 등록 |
| GET | `/agents/{agent_id}` | Agent 동의 내역 조회 |
| POST | `/agents/{agent_id}` | Agent 동의 처리 |

### 승인 `/api/v1/approvals`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/` | 승인 요청 목록 (유형·상태 필터, 페이징) |
| GET | `/{approval_req_id}` | 승인 요청 상세 |
| POST | `/{approval_req_id}/approve` | 승인 처리 (→ Agent 상태 DEV) |
| POST | `/{approval_req_id}/reject` | 반려 처리 (→ Agent 상태 REJECTED) |

### 권한 `/api/v1/permissions`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/ext` | 외부 권한 마스터 목록 |
| POST | `/ext` | 외부 권한 마스터 등록 |
| GET | `/users/{user_id}` | 사용자 외부 권한 목록 |
| POST | `/users/{user_id}` | 사용자 외부 권한 부여 |
| DELETE | `/users/{user_id}/{permission_id}` | 사용자 외부 권한 해제 |

---

## 공통 응답 형식

```json
// 단건 응답
{
  "success": true,
  "data": { ... },
  "message": "요청이 성공적으로 처리되었습니다."
}

// 페이징 응답
{
  "success": true,
  "data": [ ... ],
  "total": 100,
  "offset": 0,
  "limit": 20,
  "message": "요청이 성공적으로 처리되었습니다."
}

// 오류 응답
{
  "success": false,
  "data": null,
  "message": "에이전트을(를) 찾을 수 없습니다. (ID: abc)",
  "code": "NOT_FOUND"
}
```

## 예외 클래스

| 클래스 | HTTP | 코드 |
|-------|------|------|
| `NotFoundError` | 404 | `NOT_FOUND` |
| `DuplicateError` | 409 | `DUPLICATE` |
| `ValidationError` | 422 | `VALIDATION_ERROR` |
| `BusinessRuleError` | 400 | `BUSINESS_RULE_ERROR` |
| `UnauthorizedError` | 401 | `UNAUTHORIZED` |
| `ForbiddenError` | 403 | `FORBIDDEN` |

---

## 확장 가이드

### 새 도메인 추가 시 순서

```
1. app/domain/{domain}/entities.py       — 엔티티 정의 (dataclass)
2. app/domain/{domain}/repositories.py  — 리포지토리 인터페이스 (ABC)
3. app/infrastructure/orm/{domain}_models.py       — ORM 모델
4. app/infrastructure/repositories/{domain}_repository.py — 구현체
5. app/application/{domain}/services.py — 유즈케이스
6. app/presentation/api/v1/{domain}/schemas.py — Pydantic 스키마
7. app/presentation/api/v1/{domain}/router.py  — FastAPI 라우터
8. app/presentation/api/v1/router.py           — 라우터 등록
```

### 여러 리포지토리를 하나의 트랜잭션으로 처리해야 할 때

```
1. app/domain/{domain}/unit_of_work.py                — UoW 인터페이스 (ABC)
2. app/infrastructure/unit_of_work/{domain}_uow.py    — UoW 구현체
3. app/application/{domain}/services.py               — with self._uow: ... uow.commit()
4. app/presentation/api/v1/{domain}/router.py         — UoW 주입
```
