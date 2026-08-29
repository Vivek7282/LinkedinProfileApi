"""Main FastAPI application entrypoint."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from app.api.deps import cleanup_client
from app.api.routes import router as api_router
from app.client.exceptions import LinkedInClientError
from app.core.config import settings
from app.core.logging import logger
from app.schemas.response import ErrorResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup and shutdown events."""
    logger.info(f"Starting {settings.APP_NAME} in '{settings.APP_ENV}' mode...")
    if not settings.has_linkedin_credentials:
        logger.warning(
            "⚠️ No LinkedIn session cookies (LINKEDIN_LI_AT) found in environment. "
            "Profile extraction requests will return 401 until valid cookies are configured."
        )
    else:
        logger.info("✅ LinkedIn session authentication cookies loaded.")
    yield
    logger.info("Shutting down application...")
    await cleanup_client()


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Production-ready, reverse-engineered LinkedIn Profile API. "
        "Directly hits LinkedIn internal Voyager/Dash endpoints to fetch comprehensive profile details "
        "(experience, education, skills, certifications, languages, high-res photos, about bio) "
        "as clean structured JSON without a headless browser."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    lifespan=lifespan,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception Handlers
@app.exception_handler(LinkedInClientError)
async def linkedin_client_exception_handler(request: Request, exc: LinkedInClientError) -> JSONResponse:
    """Handle domain-specific LinkedIn client errors."""
    logger.warning(f"LinkedInClientError [{exc.error_code}]: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_code=exc.error_code,
            message=exc.message,
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle request validation errors."""
    error_details = []
    for err in exc.errors():
        loc = " -> ".join([str(l) for l in err.get("loc", [])])
        msg = err.get("msg", "Invalid field")
        error_details.append(f"{loc}: {msg}")
    
    formatted_msg = "; ".join(error_details)
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            status_code=422,
            error_code="VALIDATION_ERROR",
            message=f"Request validation failed: {formatted_msg}",
        ).model_dump(),
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle FastAPI HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_code=f"HTTP_{exc.status_code}",
            message=str(exc.detail),
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for unhandled server exceptions."""
    logger.exception(f"Unhandled internal server error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_SERVER_ERROR",
            message="An unexpected internal server error occurred while processing the request.",
        ).model_dump(),
    )


# Root Redirect
@app.get("/", include_in_schema=False)
async def root_redirect():
    """Redirect root path to interactive Swagger API documentation."""
    return RedirectResponse(url="/docs")


# Mount API Router
app.include_router(api_router, prefix=settings.API_PREFIX)
