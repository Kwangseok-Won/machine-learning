import os
from pathlib import Path

from sqlalchemy import (
    URL,
    Boolean,
    CheckConstraint,
    Column,
    Engine,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
)

BASE_DIR = Path(__file__).resolve().parent
metadata = MetaData()
entries = Table(
    "study_entries",
    metadata,
    Column("profile", String(64), primary_key=True),
    Column("key", String(128), primary_key=True),
    Column("progress", Integer, nullable=False, server_default="0"),
    Column("completed", Boolean, nullable=False, server_default="0"),
    Column("bookmarked", Boolean, nullable=False, server_default="0"),
    Column("note", Text, nullable=False, server_default=""),
    Column("anchor", String(512), nullable=False, server_default=""),
    Column("updated_at", String(32), nullable=False),
    CheckConstraint("progress BETWEEN 0 AND 100", name="progress_range"),
    CheckConstraint("length(note) <= 5000", name="note_length"),
    CheckConstraint("length(anchor) <= 512", name="anchor_length"),
)


def open_database() -> Engine:
    file = Path(os.environ.get("STUDY_DB_PATH", BASE_DIR / "var/study.sqlite3"))
    file.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(
        URL.create("sqlite", database=str(file.resolve())),
        connect_args={"timeout": 10, "check_same_thread": False},
    )
