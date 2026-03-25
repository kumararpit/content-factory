import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# ---------------------------------------------------------------------------
# Make the project root available on sys.path so that `shared` is importable
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ---------------------------------------------------------------------------
# Import the shared Base (and all models that register to it)
# ---------------------------------------------------------------------------
from shared.models import Base  # noqa: E402  (must come after sys.path tweak)
import shared.models  # noqa: F401  ensure all model classes are registered

# Alembic Config object — gives access to values in alembic.ini
config = context.config

# Set up Python logging from the alembic.ini [loggers] section
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# The SQLAlchemy MetaData to use for --autogenerate
target_metadata = Base.metadata

# ---------------------------------------------------------------------------
# Override sqlalchemy.url at runtime using the DATABASE_URL env variable.
# Alembic uses a synchronous driver; replace the async prefix when present.
# ---------------------------------------------------------------------------
def get_sync_url() -> str:
    url = os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg2://arpit:password@localhost/content_factory",
    )
    # asyncpg URLs are async-only; swap to the sync psycopg2 dialect for Alembic
    url = url.replace("postgresql+asyncpg://", "postgresql+psycopg2://")
    return url


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (no live DB connection required)."""
    url = get_sync_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode (connects to a live DB)."""
    # Inject our URL into the config so engine_from_config picks it up
    config.set_main_option("sqlalchemy.url", get_sync_url())

    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
