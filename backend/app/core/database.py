from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from app.core.config import settings
import logging

<<<<<<< HEAD
logger = logging.getLogger(__name__)

# Database engine configuration
# Supports both SQLite (development) and PostgreSQL (production)
=======
# Create database engine with appropriate settings for SQLite, LibSQL (Turso), or PostgreSQL
>>>>>>> 1a8e6c7cd7a34495cb9228b01c0f76864655a776
if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite configuration
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False
    )
elif settings.DATABASE_URL.startswith("libsql"):
    # Turso LibSQL configuration
    # Format: libsql://[database-name].turso.io?authToken=[token]
    # Or use TURSO_DATABASE_URL and TURSO_AUTH_TOKEN separately
    import libsql_experimental as libsql
    from sqlalchemy.pool import StaticPool

    # Wrapper class to add missing methods
    class LibSQLConnectionWrapper:
        def __init__(self, conn):
            self._conn = conn

        def __getattr__(self, name):
            # Add dummy create_function method
            if name == 'create_function':
                return lambda *args, **kwargs: None
            return getattr(self._conn, name)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return self._conn.__exit__(*args)

    # Extract database URL and auth token
    db_url = settings.TURSO_DATABASE_URL if hasattr(settings, 'TURSO_DATABASE_URL') else settings.DATABASE_URL
    auth_token = settings.TURSO_AUTH_TOKEN if hasattr(settings, 'TURSO_AUTH_TOKEN') else None

    # Create connection URL for SQLAlchemy
    if auth_token:
        # Use libsql connector with auth token
        def creator():
            conn = libsql.connect(db_url, auth_token=auth_token)
            return LibSQLConnectionWrapper(conn)

        engine = create_engine(
            "sqlite://",  # Dummy URL for SQLAlchemy
            creator=creator,
            poolclass=StaticPool,
            connect_args={"check_same_thread": False}
        )
    else:
        # Fallback to direct URL (if auth token is in URL)
        engine = create_engine(
            settings.DATABASE_URL,
            connect_args={"check_same_thread": False}
        )
else:
    # PostgreSQL-optimized configuration
    engine = create_engine(
        settings.DATABASE_URL,
        # Connection pool settings
        poolclass=QueuePool,
        pool_size=10,              # Number of connections to maintain
        max_overflow=20,           # Additional connections when pool is full
        pool_pre_ping=True,        # Verify connections before using
        pool_recycle=3600,         # Recycle connections after 1 hour

        # Performance settings
        echo=False,                # Set to True for SQL query logging (development only)
        echo_pool=False,           # Set to True for connection pool logging

        # Connection arguments
        connect_args={
            "connect_timeout": 10,
            "options": "-c timezone=utc",  # Force UTC timezone
        }
    )

# Log database connection info
logger.info(f"Database engine created: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'local'}")

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False  # Prevent lazy loading issues after commit
)

# Base class for models
Base = declarative_base()


# Dependency to get database session
def get_db():
    """
    Database session dependency for FastAPI routes

    Usage:
        from fastapi import Depends
        from app.core.database import get_db

        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()

    Features:
        - Automatic session cleanup
        - Transaction rollback on errors
        - Connection pooling

    Note:
        The endpoint is responsible for calling db.commit() explicitly.
        This function only handles cleanup and error rollback.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


# Event listeners for connection pool monitoring (optional, for debugging)
@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Log new database connections"""
    logger.debug("New database connection established")


@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Log connection checkout from pool"""
    logger.debug("Connection checked out from pool")


# Health check function
def check_database_health() -> bool:
    """
    Check if database is accessible and healthy

    Returns:
        bool: True if database is healthy, False otherwise
    """
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return False

