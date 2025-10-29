from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Database engine configuration
# Supports both SQLite (development) and PostgreSQL (production)
if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite configuration
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False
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

