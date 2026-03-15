"""
데이터베이스 연결 및 세션 관리 모듈
Oracle DB에 대한 동기/비동기 엔진과 세션을 제공합니다.
"""
from collections.abc import AsyncGenerator, Generator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# python-oracledb는 기본적으로 thin 모드로 동작합니다 (Oracle Client 불필요).
# Oracle Client가 설치된 환경에서 thick 모드를 사용하려면 아래 주석을 해제하세요.
# import oracledb
# oracledb.init_oracle_client(lib_dir="/path/to/oracle/instant_client")

# -------------------------------------------------------
# 동기 엔진 및 세션 설정
# -------------------------------------------------------
sync_engine = create_engine(
    settings.SYNC_DATABASE_URL,
    echo=settings.DEBUG,          # SQL 로그 출력 (디버그 모드)
    pool_size=10,                  # 커넥션 풀 크기
    max_overflow=20,               # 최대 초과 연결 수
    pool_pre_ping=True,            # 연결 유효성 사전 검증
    pool_recycle=3600,             # 1시간마다 연결 재생성
)

SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

# -------------------------------------------------------
# 비동기 엔진 및 세션 설정
# -------------------------------------------------------
async_engine = create_async_engine(
    settings.ASYNC_DATABASE_URL,
    echo=settings.DEBUG,           # SQL 로그 출력 (디버그 모드)
    pool_size=10,                   # 커넥션 풀 크기
    max_overflow=20,                # 최대 초과 연결 수
    pool_pre_ping=True,             # 연결 유효성 사전 검증
    pool_recycle=3600,              # 1시간마다 연결 재생성
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# -------------------------------------------------------
# 의존성 주입용 세션 제공 함수
# -------------------------------------------------------
def get_db() -> Generator[Session, None, None]:
    """
    동기 DB 세션 의존성 함수 (FastAPI Depends 용)
    요청 처리 후 세션을 자동으로 닫습니다.
    """
    db = SyncSessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    비동기 DB 세션 의존성 함수 (FastAPI Depends 용)
    요청 처리 후 세션을 자동으로 닫습니다.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
