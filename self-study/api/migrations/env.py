from alembic import context

from database import metadata, open_database


def run_migrations() -> None:
    attributes = {"target_metadata": metadata, "render_as_batch": True}
    if context.is_offline_mode():
        context.configure(dialect_name="sqlite", literal_binds=True, **attributes)
        with context.begin_transaction():
            context.run_migrations()
        return

    engine = open_database()
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, **attributes)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


run_migrations()
