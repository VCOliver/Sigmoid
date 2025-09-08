"""
Database configuration and session management.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from typing import Generator, Optional
import os

# Create base class for our models
Base = declarative_base()

class DatabaseManager:
    """Manages database connections and sessions."""
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize the database manager.
        
        Args:
            database_url: Database connection URL. If None, uses SQLite in-memory database.
        """
        if database_url is None:
            database_url = "sqlite:///sigaa_scrapping.db"
        
        self.engine = create_engine(
            database_url,
            echo=False,  # Set to True for SQL logging
            connect_args={"check_same_thread": False} if "sqlite" in database_url else {}
        )
        
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
    
    def create_tables(self):
        """Create all tables in the database."""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """Drop all tables in the database."""
        Base.metadata.drop_all(bind=self.engine)
    
    def get_session(self) -> Generator[Session, None, None]:
        """
        Get a database session.
        
        Yields:
            SQLAlchemy session
        """
        session = self.SessionLocal()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_session_sync(self) -> Session:
        """
        Get a synchronous database session.
        
        Returns:
            SQLAlchemy session
        """
        return self.SessionLocal()


# Global database manager instance
db_manager = DatabaseManager()

def get_db() -> Generator[Session, None, None]:
    """Dependency for getting database sessions."""
    yield from db_manager.get_session()

def init_db():
    """Initialize the database with tables."""
    db_manager.create_tables()
