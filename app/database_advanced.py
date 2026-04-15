"""
Advanced Database Setup - PostgreSQL with SQLAlchemy
Auto-migration and connection pooling
"""

import logging
from sqlalchemy import create_engine, event, pool
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from app.config_advanced import settings

logger = logging.getLogger(__name__)

# Database base for all models
Base = declarative_base()

# Connection string - uses psycopg2 driver
DATABASE_URL = settings.database.url

# Create synchronous engine for session management
engine = create_engine(
    DATABASE_URL,
    echo=settings.database.echo,
    poolclass=pool.QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
    pool_recycle=3600,  # Recycle connections every hour
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)


def get_db():
    """
    Dependency for getting database session
    Use in routes with Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        db.close()


def init_db():
    """Initialize database - create all tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        raise


def drop_db():
    """Drop all tables - use with caution!"""
    Base.metadata.drop_all(bind=engine)
    logger.warning("⚠️ All database tables dropped")


class DatabaseManager:
    """Advanced database management"""
    
    @staticmethod
    def get_session():
        """Get a new session"""
        return SessionLocal()
    
    @staticmethod
    def health_check():
        """Check database connection health"""
        try:
            with engine.connect() as conn:
                conn.exec_driver_sql("SELECT 1")
            return {"status": "healthy"}
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}
    
    @staticmethod
    def get_pool_status():
        """Get connection pool status"""
        pool = engine.pool
        return {
            "size": pool.size(),
            "checked_in": pool.checkedin(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
            "total": pool.size() + pool.overflow(),
        }
