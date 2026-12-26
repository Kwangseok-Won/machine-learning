import hashlib
import os
import re
import secrets
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Annotated, Self

from fastapi import Depends, FastAPI, Path, Request, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import delete, select
from sqlalchemy.dialects.sqlite import insert

from database import entries, open_database

COOKIE = "study_profile"
Key = Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,128}$")]
PUBLIC_COLUMNS = [column for column in entries.c if column.name != "profile"]


class StudyPatch(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    progress: int = Field(default=0, ge=0, le=100)
    completed: bool = False
    bookmarked: bool = False
    note: str = Field(default="", max_length=5000)
    anchor: str = Field(default="", max_length=512)

    @model_validator(mode="after")
    def require_change(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Supply at least one field")
        return self


class Entry(BaseModel):
    key: str
    progress: int
    completed: bool
    bookmarked: bool
    note: str
    anchor: str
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


app = FastAPI(
    title="Study API",
    lifespan=lifespan,
    openapi_url="/api/openapi.json",
    docs_url=None,
    redoc_url=None,
)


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


@app.get("/api/health")
def health() -> dict[str, str]:
    with app.state.db.connect() as connection:
        connection.execute(select(entries.c.key).limit(1))
    return {"status": "ok"}


@app.get("/api/study")
def history(profile: Profile) -> History:
    statement = (
        select(*PUBLIC_COLUMNS)
        .where(entries.c.profile == profile)
        .order_by(entries.c.updated_at.desc(), entries.c.key)
    )
    with app.state.db.connect() as connection:
        return History(entries=connection.execute(statement).mappings().all())


@app.patch("/api/study/{key}")
def update(key: Key, patch: StudyPatch, profile: Profile) -> Entry:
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


@app.delete("/api/study/{key}", status_code=204)
def reset(key: Key, profile: Profile) -> None:
    statement = delete(entries).where(
        entries.c.profile == profile, entries.c.key == key
    )
    with app.state.db.begin() as connection:
        connection.execute(statement)
