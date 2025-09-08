"""
Test configuration and fixtures.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sigaa_scrapping.database import Base, DatabaseManager
from sigaa_scrapping.models import Subject
from sigaa_scrapping.repositories import SubjectRepository


@pytest.fixture(scope="function")
def test_db():
    """Create a test database for each test function."""
    # Use in-memory SQLite database for testing
    db_manager = DatabaseManager("sqlite:///:memory:")
    db_manager.create_tables()
    
    yield db_manager
    
    # Cleanup is automatic with in-memory database


@pytest.fixture(scope="function")
def test_session(test_db):
    """Create a test database session."""
    session = test_db.get_session_sync()
    yield session
    session.close()


@pytest.fixture(scope="function")
def subject_repository(test_session):
    """Create a subject repository for testing."""
    return SubjectRepository(test_session)


@pytest.fixture
def sample_subject():
    """Create a sample subject for testing."""
    return Subject(
        code="MAT001",
        name="Cálculo 1",
        type="DISCIPLINA",
        credits=6,
        syllabus="Limites, derivadas e integrais básicas."
    )


@pytest.fixture
def sample_subjects():
    """Create multiple sample subjects for testing."""
    return [
        Subject(
            code="MAT001",
            name="Cálculo 1",
            type="DISCIPLINA",
            credits=6,
            syllabus="Limites, derivadas e integrais básicas."
        ),
        Subject(
            code="MAT002",
            name="Cálculo 2",
            type="DISCIPLINA",
            credits=6,
            syllabus="Integrais múltiplas e séries."
        ),
        Subject(
            code="FIS001",
            name="Física 1",
            type="DISCIPLINA",
            credits=4,
            syllabus="Mecânica clássica."
        ),
        Subject(
            code="INF001",
            name="Introdução à Programação",
            type="DISCIPLINA",
            credits=4,
            syllabus="Conceitos básicos de programação."
        )
    ]
