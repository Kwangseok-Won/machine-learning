"""Migrate a local study database and serve the API behind the web app."""

import argparse

import uvicorn
from alembic import command
from alembic.config import Config

from database import BASE_DIR


def migrate() -> None:
    command.upgrade(Config(BASE_DIR / "alembic.ini"), "head")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    migrate()
    uvicorn.run("main:app", host="127.0.0.1", port=args.port)
