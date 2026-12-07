import re
import time
import uuid
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.engine import Engine

from app.db.database import engine
from app.db.models import Base
from app.logging_config import configure_logging
from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError

logger = structlog.get_logger("netpulse")
REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def create_app(database_engine: Engine = engine) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        Base.metadata.create_all(bind=database_engine)
        yield

    configure_logging()
    application = FastAPI(
        title="NetPulse API",
        version="2.0.0",
        description="Persistent network-device inventory, offline alerts and request tracing.",
        lifespan=lifespan,
    )
    application.include_router(router)

    @application.middleware("http")
    async def request_context(request: Request, call_next):
        structlog.contextvars.clear_contextvars()
        supplied_id = request.headers.get("X-Request-ID", "")
        request_id = supplied_id if REQUEST_ID_PATTERN.fullmatch(supplied_id) else uuid.uuid4().hex
        request.state.request_id = request_id
        structlog.contextvars.bind_contextvars(request_id=request_id)
        started = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        except Exception as exc:
            logger.exception("request_failed", exception_type=type(exc).__name__)
            raise
        finally:
            logger.info(
                "request_completed", method=request.method, path=request.url.path,
                status_code=status_code,
                duration_ms=round((time.perf_counter() - started) * 1000, 2),
            )
            structlog.contextvars.clear_contextvars()

    @application.exception_handler(DeviceAlreadyExistsError)
    async def device_already_exists_handler(request: Request, exc: DeviceAlreadyExistsError) -> JSONResponse:
        logger.warning("device_already_exists", error_type=type(exc).__name__, device_id=exc.device_id)
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @application.exception_handler(DeviceNotFoundError)
    async def device_not_found_handler(request: Request, exc: DeviceNotFoundError) -> JSONResponse:
        logger.warning("device_not_found", error_type=type(exc).__name__, device_id=exc.device_id)
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @application.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
            headers={"X-Request-ID": getattr(request.state, "request_id", uuid.uuid4().hex)},
        )

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()
