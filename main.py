"""
FastAPI 애플리케이션 진입점
Agent System API 서버를 초기화하고 실행합니다.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.presentation.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작/종료 시 실행되는 라이프스팬 핸들러"""
    # 앱 시작 시 처리
    print(f"[시작] {settings.APP_NAME} v{settings.APP_VERSION} 서버를 시작합니다.")
    yield
    # 앱 종료 시 처리
    print(f"[종료] {settings.APP_NAME} 서버를 종료합니다.")


def create_application() -> FastAPI:
    """FastAPI 애플리케이션 인스턴스를 생성하고 구성합니다."""
    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS 미들웨어 설정
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 운영 환경에서는 실제 도메인으로 제한 필요
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 예외 핸들러 등록
    register_exception_handlers(application)

    # API v1 라우터 등록
    application.include_router(api_router, prefix="/api/v1")

    return application


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
