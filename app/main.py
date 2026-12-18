"""FastAPI application entry point for StarSprout."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import __version__
from app.routes import router
from app.schemas import SUPPORTED_THEMES, ErrorResponse

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _format_validation_error(err: dict[str, object]) -> str:
    """Convert a Pydantic/FastAPI error dictionary into a user-friendly message."""
    raw_msg = str(err.get("msg", "Invalid input."))
    clean_msg = raw_msg.removeprefix("Value error, ").strip()
    err_type = str(err.get("type", ""))
    loc = err.get("loc", ())

    if err_type == "missing" and isinstance(loc, (list, tuple)):
        if len(loc) > 1:
            field_name = str(loc[-1])
            return f"Missing required field '{field_name}'."
        return "Request body is required and must be a JSON object."

    if err_type == "model_attributes_type":
        return "Request body must be a JSON object with 'theme' and 'difficulty'."

    if err_type == "extra_forbidden" and isinstance(loc, (list, tuple)) and len(loc) > 1:
        field_name = str(loc[-1])
        return f"Unexpected field '{field_name}' is not allowed."

    if err_type == "json_invalid":
        return "Malformed JSON request body."

    return clean_msg


def create_app() -> FastAPI:
    """Create and configure the StarSprout FastAPI application."""
    application = FastAPI(
        title="StarSprout – AI Quest Composer for Indie RPGs",
        description=(
            "Procedural RPG quest generation API supporting six fantasy and sci-fi "
            "themes, difficulty scaling (1–5), and recent quest history."
        ),
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    if STATIC_DIR.exists():
        application.mount(
            "/static",
            StaticFiles(directory=str(STATIC_DIR)),
            name="static",
        )

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        """Return clear, structured 422 messages for validation failures."""
        messages = [_format_validation_error(err) for err in exc.errors()]
        summary = messages[0] if messages else "Invalid request parameters."
        payload = ErrorResponse(detail=summary, errors=messages)
        return JSONResponse(status_code=422, content=payload.model_dump())

    @application.exception_handler(ValueError)
    async def value_error_handler(
        _request: Request,
        exc: ValueError,
    ) -> JSONResponse:
        """Handle domain ValueError exceptions cleanly."""
        message = str(exc) or "Invalid value provided."
        payload = ErrorResponse(detail=message, errors=[message])
        return JSONResponse(status_code=400, content=payload.model_dump())

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request,
        _exc: Exception,
    ) -> JSONResponse:
        """Prevent unhandled exceptions from leaking stack traces."""
        payload = ErrorResponse(
            detail="An unexpected internal error occurred.",
            errors=["Please try again later."],
        )
        return JSONResponse(status_code=500, content=payload.model_dump())

    @application.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index_page(request: Request) -> HTMLResponse:
        """Render the StarSprout web interface."""
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "themes": SUPPORTED_THEMES,
                "version": __version__,
            },
        )

    application.include_router(router)
    return application


app = create_app()
