import hashlib
import os
import re
import secrets
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from http import HTTPStatus
from typing import Annotated, Literal, Self

from fastapi import Depends, FastAPI, Path, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import delete, select
from sqlalchemy.dialects.sqlite import insert
from starlette.exceptions import HTTPException

from database import entries, open_database

COOKIE = "study_profile"
KEY_PATTERN = r"^[A-Za-z0-9_-]{1,128}$"
Key = Annotated[str, Path(pattern=KEY_PATTERN)]
PUBLIC_COLUMNS = [column for column in entries.c if column.name != "profile"]
PROBLEM_MEDIA_TYPE = "application/problem+json"


class Problem(BaseModel):
    type: Literal["about:blank"]
    title: str
    status: int = Field(ge=400, le=599)
    detail: str


class StudyAPI(FastAPI):
    def openapi(self) -> dict:
        if self.openapi_schema is not None:
            return self.openapi_schema
        schema = super().openapi()
        # FastAPI documents additional response models as application/json.
        # Match the Problem model rather than rewriting unrelated error bodies.
        for path in schema["paths"].values():
            for operation in path.values():
                for response in operation.get("responses", {}).values():
                    content = response.get("content", {})
                    model = content.get("application/json", {}).get("schema", {})
                    if model.get("$ref") == "#/components/schemas/Problem":
                        content[PROBLEM_MEDIA_TYPE] = content.pop("application/json")
        return schema


class StudyPatch(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, json_schema_extra={"minProperties": 1}
    )

    # Missing fields must stay absent in generated clients and partial writes.
    progress: int = Field(default_factory=int, ge=0, le=100)
    completed: bool = Field(default_factory=bool)
    bookmarked: bool = Field(default_factory=bool)
    note: str = Field(default_factory=str, max_length=5000)
    anchor: str = Field(default_factory=str, max_length=512)

    @field_validator("progress", mode="before")
    @classmethod
    def json_integer(cls, value: object) -> object:
        # JSON Schema integers include numbers like 10.0 or 1e1.
        if isinstance(value, float) and value.is_integer():
            return int(value)
        return value

    @model_validator(mode="after")
    def require_change(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Supply at least one field")
        return self


class Entry(BaseModel):
    key: str = Field(pattern=KEY_PATTERN)
    progress: int = Field(ge=0, le=100)
    completed: bool
    bookmarked: bool
    note: str = Field(max_length=5000)
    anchor: str = Field(max_length=512)
    updated_at: datetime


class History(BaseModel):
    entries: list[Entry]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = open_database()
    try:
        yield
    finally:
        app.state.db.dispose()


INVALID_INPUT = {422: {"model": Problem, "description": "Invalid key or fields"}}
app = StudyAPI(
    title="Study API",
    description="Reading progress, bookmarks and notes scoped to a browser cookie.",
    version="0.2.0",
    servers=[{"url": "/"}],
    openapi_tags=[{"name": "Study", "description": "Local reading records and health"}],
    lifespan=lifespan,
    openapi_url="/api/openapi.json",
    docs_url=None,
    redoc_url=None,
    responses={500: {"model": Problem, "description": "Internal server error"}},
)


def problem(status: int, detail: str) -> JSONResponse:
    body = Problem(
        type="about:blank",
        title=HTTPStatus(status).phrase,
        status=status,
        detail=detail,
    )
    return JSONResponse(
        status_code=status,
        content=body.model_dump(),
        media_type=PROBLEM_MEDIA_TYPE,
        headers={"Cache-Control": "private, no-store"},
    )


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # Validation errors can contain the full note and arbitrary property names.
    return problem(422, "Check the page key and the supplied study fields.")


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    response = problem(exc.status_code, "The API could not handle this request.")
    if exc.headers and "Allow" in exc.headers:
        response.headers["Allow"] = exc.headers["Allow"]
    return response


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception):
    return problem(500, "The study service could not complete the request.")


def browser_profile(request: Request, response: Response) -> str:
    response.headers["Cache-Control"] = "private, no-store"
    token = request.cookies.get(COOKIE, "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        token = secrets.token_urlsafe(32)
        response.set_cookie(
            COOKIE,
            token,
            max_age=365 * 24 * 60 * 60,
            path="/api/study",
            secure=os.getenv("STUDY_COOKIE_SECURE") == "1",
            httponly=True,
            samesite="strict",
        )
    return hashlib.sha256(token.encode("ascii")).hexdigest()


Profile = Annotated[str, Depends(browser_profile)]


@app.get("/api/health", operation_id="health", tags=["Study"])
def health() -> dict[str, Literal["ok"]]:
    """Check that the study database is readable."""
    with app.state.db.connect() as connection:
        connection.execute(select(entries.c.key).limit(1))
    return {"status": "ok"}


@app.get("/api/study", operation_id="getStudy", tags=["Study"])
def history(profile: Profile) -> History:
    """List this browser's records, newest first. Set a profile cookie if absent."""
    statement = (
        select(*PUBLIC_COLUMNS)
        .where(entries.c.profile == profile)
        .order_by(entries.c.updated_at.desc(), entries.c.key)
    )
    with app.state.db.connect() as connection:
        return History(entries=connection.execute(statement).mappings().all())


@app.patch(
    "/api/study/{key}",
    operation_id="updateStudy",
    tags=["Study"],
    responses={
        400: {"model": Problem, "description": "Unreadable request body"},
        **INVALID_INPUT,
    },
)
def update(key: Key, patch: StudyPatch, profile: Profile) -> Entry:
    """Store at least one field, keeping the other fields unchanged."""
    # Let SQLite merge simultaneous changes to different fields in a single write.
    changes = patch.model_dump(exclude_unset=True)
    changes["updated_at"] = datetime.now(UTC).isoformat(timespec="microseconds")
    statement = (
        insert(entries)
        .values(profile=profile, key=key, **changes)
        .on_conflict_do_update(
            index_elements=[entries.c.profile, entries.c.key], set_=changes
        )
        .returning(*PUBLIC_COLUMNS)
    )
    with app.state.db.begin() as connection:
        return Entry.model_validate(connection.execute(statement).mappings().one())


@app.delete(
    "/api/study/{key}",
    operation_id="deleteStudy",
    status_code=204,
    tags=["Study"],
    responses=INVALID_INPUT,
)
def reset(key: Key, profile: Profile) -> None:
    """Remove this browser's record for a page, if present."""
    statement = delete(entries).where(
        entries.c.profile == profile, entries.c.key == key
    )
    with app.state.db.begin() as connection:
        connection.execute(statement)
