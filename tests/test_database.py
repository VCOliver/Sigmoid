"""
Tests for database configuration and management.
"""
import pytest
import tempfile
import os
from sqlalchemy.exc import OperationalError
from sigaa_scrapping.database import DatabaseManager
from sigaa_scrapping.models import Subject


class TestDatabaseManager:
    """Test the DatabaseManager class."""
    
    def test_in_memory_database(self):
        """Test creating an in-memory database."""
        db_manager = DatabaseManager("sqlite:///:memory:")
        assert db_manager.engine is not None
        assert db_manager.SessionLocal is not None
        
        # Test creating tables
        db_manager.create_tables()
        
        # Test session creation
        session = db_manager.get_session_sync()
        assert session is not None
        session.close()
    
    def test_file_database(self):
        """Test creating a file-based database."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
            db_path = tmp_file.name
        
        try:
            db_url = f"sqlite:///{db_path}"
            db_manager = DatabaseManager(db_url)
            
            # Create tables
            db_manager.create_tables()
            
            # Verify file exists
            assert os.path.exists(db_path)
            
            # Test basic operations
            session = db_manager.get_session_sync()
            
            subject = Subject(
                code="TEST001",
                name="Test Subject",
                type="DISCIPLINA",
                credits=4
            )
            
            session.add(subject)
            session.commit()
            
            # Verify data persists
            retrieved = session.query(Subject).filter(Subject.code == "TEST001").first()
            assert retrieved is not None
            assert retrieved.name == "Test Subject" # pyright: ignore[reportGeneralTypeIssues]
            
            session.close()
            
        finally:
            # Cleanup
            if os.path.exists(db_path):
                os.unlink(db_path)
    
    def test_default_database_url(self):
        """Test default database URL."""
        db_manager = DatabaseManager()
        # Should use default SQLite database
        assert "sqlite" in str(db_manager.engine.url)
    
    def test_session_context_manager(self):
        """Test database session context manager."""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        
        # Test successful transaction
        with next(db_manager.get_session()) as session:
            subject = Subject(
                code="TEST001",
                name="Test Subject",
                type="DISCIPLINA",
                credits=4
            )
            session.add(subject)
            session.commit()
        
        # Verify data was saved
        with next(db_manager.get_session()) as session:
            retrieved = session.query(Subject).filter(Subject.code == "TEST001").first()
            assert retrieved is not None
    
    def test_session_rollback_on_error(self):
        """Test session rollback on error."""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        
        # First, add a subject
        with next(db_manager.get_session()) as session:
            subject = Subject(
                code="TEST001",
                name="Test Subject",
                type="DISCIPLINA",
                credits=4
            )
            session.add(subject)
            session.commit()
        
        # Try to add duplicate (should rollback)
        try:
            with next(db_manager.get_session()) as session:
                duplicate = Subject(
                    code="TEST001",  # Same code, should cause error
                    name="Duplicate Subject",
                    type="DISCIPLINA",
                    credits=2
                )
                session.add(duplicate)
                session.commit()
        except Exception:
            pass  # Expected to fail
        
        # Verify original subject still exists and wasn't affected
        with next(db_manager.get_session()) as session:
            subject = session.query(Subject).filter(Subject.code == "TEST001").first()
            assert subject is not None
            assert subject.name == "Test Subject"  # Original name, not duplicate
    
    def test_drop_tables(self):
        """Test dropping all tables."""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        
        # Add some data
        with next(db_manager.get_session()) as session:
            subject = Subject(
                code="TEST001",
                name="Test Subject",
                type="DISCIPLINA",
                credits=4
            )
            session.add(subject)
            session.commit()
        
        # Drop tables
        db_manager.drop_tables()
        
        # Verify tables are gone (should raise OperationalError)
        with pytest.raises(OperationalError):
            with next(db_manager.get_session()) as session:
                session.query(Subject).first()
    
    def test_multiple_sessions(self):
        """Test multiple concurrent sessions."""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        
        # Create two sessions
        session1 = db_manager.get_session_sync()
        session2 = db_manager.get_session_sync()
        
        try:
            # Add data in session1
            subject1 = Subject(code="TEST001", name="Subject 1", type="DISCIPLINA", credits=4)
            session1.add(subject1)
            session1.commit()
            
            # Add data in session2
            subject2 = Subject(code="TEST002", name="Subject 2", type="ATIVIDADE", credits=6)
            session2.add(subject2)
            session2.commit()
            
            # Verify both subjects exist
            count1 = session1.query(Subject).count()
            count2 = session2.query(Subject).count()
            
            assert count1 == 2
            assert count2 == 2
            
        finally:
            session1.close()
            session2.close()
