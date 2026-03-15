"""
애플리케이션 설정 관리 모듈
pydantic-settings를 사용하여 .env 파일에서 환경 변수를 로드합니다.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """애플리케이션 전역 설정 클래스"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # 데이터베이스 설정
    DB_HOST: str = "localhost"
    DB_PORT: int = 1521
    DB_SERVICE: str = "FREEPDB1"
    DB_USERNAME: str = "myuser"
    DB_PASSWORD: str = "mypassword"

    # 애플리케이션 설정
    APP_NAME: str = "Agent System API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    @property
    def DB_DSN(self) -> str:
        """Oracle DB 연결 DSN 문자열을 반환합니다."""
        return f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_SERVICE}"

    @property
    def SYNC_DATABASE_URL(self) -> str:
        """동기 Oracle DB 연결 URL을 반환합니다."""
        return (
            f"oracle+oracledb://{self.DB_USERNAME}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/?service_name={self.DB_SERVICE}"
        )

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        """비동기 Oracle DB 연결 URL을 반환합니다.
        python-oracledb는 oracle+oracledb:// URL로 동기/비동기 모두 지원합니다.
        """
        return (
            f"oracle+oracledb://{self.DB_USERNAME}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/?service_name={self.DB_SERVICE}"
        )


# 전역 설정 인스턴스 (싱글톤)
settings = Settings()
