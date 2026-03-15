"""
공통 예외 클래스 및 FastAPI 예외 핸들러 모듈
도메인 레이어에서 발생하는 비즈니스 예외를 정의하고 HTTP 응답으로 변환합니다.
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


# -------------------------------------------------------
# 도메인 공통 예외 클래스
# -------------------------------------------------------
class AppBaseException(Exception):
    """애플리케이션 기본 예외 클래스"""

    def __init__(self, message: str, code: str = "APP_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(AppBaseException):
    """요청한 리소스를 찾을 수 없을 때 발생하는 예외"""

    def __init__(self, resource: str, identifier: str | int):
        message = f"{resource}을(를) 찾을 수 없습니다. (ID: {identifier})"
        super().__init__(message=message, code="NOT_FOUND")
        self.resource = resource
        self.identifier = identifier


class DuplicateError(AppBaseException):
    """중복된 리소스 생성을 시도할 때 발생하는 예외"""

    def __init__(self, resource: str, field: str, value: str):
        message = f"이미 존재하는 {resource}입니다. ({field}: {value})"
        super().__init__(message=message, code="DUPLICATE")
        self.resource = resource
        self.field = field
        self.value = value


class ValidationError(AppBaseException):
    """입력값 유효성 검사 실패 시 발생하는 예외"""

    def __init__(self, message: str):
        super().__init__(message=message, code="VALIDATION_ERROR")


class BusinessRuleError(AppBaseException):
    """비즈니스 규칙 위반 시 발생하는 예외"""

    def __init__(self, message: str):
        super().__init__(message=message, code="BUSINESS_RULE_ERROR")


class UnauthorizedError(AppBaseException):
    """인증되지 않은 접근 시 발생하는 예외"""

    def __init__(self, message: str = "인증이 필요합니다."):
        super().__init__(message=message, code="UNAUTHORIZED")


class ForbiddenError(AppBaseException):
    """권한이 없는 접근 시 발생하는 예외"""

    def __init__(self, message: str = "접근 권한이 없습니다."):
        super().__init__(message=message, code="FORBIDDEN")


# -------------------------------------------------------
# FastAPI 예외 핸들러 등록 함수
# -------------------------------------------------------
def register_exception_handlers(app: FastAPI) -> None:
    """FastAPI 앱에 예외 핸들러를 등록합니다."""

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError):
        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )

    @app.exception_handler(DuplicateError)
    async def duplicate_handler(request: Request, exc: DuplicateError):
        return JSONResponse(
            status_code=409,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )

    @app.exception_handler(ValidationError)
    async def validation_handler(request: Request, exc: ValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )

    @app.exception_handler(BusinessRuleError)
    async def business_rule_handler(request: Request, exc: BusinessRuleError):
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )

    @app.exception_handler(UnauthorizedError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedError):
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError):
        return JSONResponse(
            status_code=403,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )

    @app.exception_handler(AppBaseException)
    async def app_base_handler(request: Request, exc: AppBaseException):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "code": exc.code,
            },
        )
