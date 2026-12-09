from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.config import settings
from app.routes import contact, health, projects

MAX_CONTACT_BODY_BYTES = settings.max_request_body_bytes


class ContactBodySizeLimitMiddleware:
    """Reject oversized contact payloads, including chunked request bodies."""

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"] != "/api/contact":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        content_length = headers.get(b"content-length")
        if content_length:
            try:
                if int(content_length) > self.max_bytes:
                    await self._send_too_large(scope, receive, send)
                    return
            except ValueError:
                pass

        body_size = 0

        async def receive_with_limit() -> Message:
            nonlocal body_size
            message = await receive()
            if message["type"] == "http.request":
                body_size += len(message.get("body", b""))
                if body_size > self.max_bytes:
                    raise RequestBodyTooLarge
            return message

        try:
            await self.app(scope, receive_with_limit, send)
        except RequestBodyTooLarge:
            await self._send_too_large(scope, receive, send)

    async def _send_too_large(self, scope: Scope, receive: Receive, send: Send) -> None:
        response = JSONResponse(
            status_code=413,
            content={"detail": "Contact submission is too large."},
        )
        await response(scope, receive, send)


class RequestBodyTooLarge(Exception):
    pass


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version=settings.api_version,
        description="A small REST API for the Astro portfolio frontend.",
    )
    application.state.settings = settings

    @application.exception_handler(RequestValidationError)
    async def validation_error_response(
        _request: Request,
        error: RequestValidationError,
    ) -> JSONResponse:
        # Return useful field errors without echoing submitted names, emails, or messages.
        details = [
            {"loc": item["loc"], "msg": item["msg"], "type": item["type"]}
            for item in error.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": details})

    application.add_middleware(
        ContactBodySizeLimitMiddleware,
        max_bytes=MAX_CONTACT_BODY_BYTES,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    application.include_router(health.router, prefix="/api")
    application.include_router(projects.router, prefix="/api")
    application.include_router(contact.router, prefix="/api")
    return application


app = create_app()
