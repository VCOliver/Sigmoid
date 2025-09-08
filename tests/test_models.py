"""
Tests for Subject model.
"""
import pytest
from sqlalchemy.exc import IntegrityError
from sigaa_scrapping.models import Subject


class TestSubjectModel:
    """Test the Subject model."""
    
    def test_subject_creation(self, sample_subject):
        """Test creating a Subject instance."""
        assert sample_subject.code == "MAT001"
        assert sample_subject.name == "Cálculo 1"
        assert sample_subject.type == "DISCIPLINA"
        assert sample_subject.credits == 6
        assert sample_subject.syllabus == "Limites, derivadas e integrais básicas."
    
    def test_subject_repr(self, sample_subject):
        """Test Subject string representation."""
        expected = "<Subject(code='MAT001', name='Cálculo 1')>"
        assert repr(sample_subject) == expected
    
    def test_subject_persistence(self, test_session, sample_subject):
        """Test saving and retrieving a subject from database."""
        # Save subject
        test_session.add(sample_subject)
        test_session.commit()
        
        # Retrieve subject
        retrieved = test_session.query(Subject).filter(Subject.code == "MAT001").first()
        
        assert retrieved is not None
        assert retrieved.code == "MAT001"
        assert retrieved.name == "Cálculo 1"
        assert retrieved.type == "DISCIPLINA"
        assert retrieved.credits == 6
    
    def test_duplicate_code_constraint(self, test_session, sample_subject):
        """Test that duplicate subject codes raise IntegrityError."""
        # Add first subject
        test_session.add(sample_subject)
        test_session.commit()
        
        # Clear the session to avoid identity conflicts
        test_session.expunge_all()
        
        # Try to add another subject with same code
        duplicate_subject = Subject(
            code="MAT001",
            name="Another Calculus",
            type="ATIVIDADE",
            credits=4
        )
        
        with pytest.raises(IntegrityError):
            test_session.add(duplicate_subject)
            test_session.commit()
        
        # Rollback to clean up
        test_session.rollback()
    
    def test_co_requisite_relationship(self, test_session):
        """Test co-requisite relationship between subjects."""
        subject1 = Subject(code="MAT001", name="Cálculo 1", type="DISCIPLINA", credits=6)
        subject2 = Subject(code="LAB001", name="Lab Cálculo 1", type="ATIVIDADE", credits=2)
        
        # Set co-requisite
        subject2.co_requisite_code = subject1.code
        
        test_session.add(subject1)
        test_session.add(subject2)
        test_session.commit()
        
        # Test relationship
        retrieved_subject2 = test_session.query(Subject).filter(Subject.code == "LAB001").first()
        assert retrieved_subject2.co_requisite_code == "MAT001"
        assert retrieved_subject2.co_requisite.code == "MAT001"
        assert retrieved_subject2.co_requisite.name == "Cálculo 1"
    
    def test_prerequisites_relationship(self, test_session):
        """Test prerequisites many-to-many relationship."""
        calc1 = Subject(code="MAT001", name="Cálculo 1", type="DISCIPLINA", credits=6)
        calc2 = Subject(code="MAT002", name="Cálculo 2", type="DISCIPLINA", credits=6)
        calc3 = Subject(code="MAT003", name="Cálculo 3", type="DISCIPLINA", credits=6)
        
        # Set prerequisites: Calc 2 requires Calc 1, Calc 3 requires Calc 1 and 2
        calc2.prerequisites.append(calc1)
        calc3.prerequisites.append(calc1)
        calc3.prerequisites.append(calc2)
        
        test_session.add_all([calc1, calc2, calc3])
        test_session.commit()
        
        # Test prerequisites
        retrieved_calc2 = test_session.query(Subject).filter(Subject.code == "MAT002").first()
        assert len(retrieved_calc2.prerequisites) == 1
        assert retrieved_calc2.prerequisites[0].code == "MAT001"
        
        retrieved_calc3 = test_session.query(Subject).filter(Subject.code == "MAT003").first()
        assert len(retrieved_calc3.prerequisites) == 2
        prerequisite_codes = {p.code for p in retrieved_calc3.prerequisites}
        assert prerequisite_codes == {"MAT001", "MAT002"}
        
        # Test reverse relationship (prerequisite_for)
        retrieved_calc1 = test_session.query(Subject).filter(Subject.code == "MAT001").first()
        assert len(retrieved_calc1.prerequisite_for) == 2
        prerequisite_for_codes = {s.code for s in retrieved_calc1.prerequisite_for}
        assert prerequisite_for_codes == {"MAT002", "MAT003"}
    
    def test_equivalents_relationship(self, test_session):
        """Test equivalents many-to-many relationship."""
        old_calc = Subject(code="MAT001", name="Cálculo A", type="DISCIPLINA", credits=6)
        new_calc = Subject(code="MAT101", name="Cálculo I", type="DISCIPLINA", credits=6)
        
        # Set equivalence
        old_calc.equivalents.append(new_calc)
        
        test_session.add_all([old_calc, new_calc])
        test_session.commit()
        
        # Test equivalents
        retrieved_old = test_session.query(Subject).filter(Subject.code == "MAT001").first()
        assert len(retrieved_old.equivalents) == 1
        assert retrieved_old.equivalents[0].code == "MAT101"
        
        # Test reverse relationship (equivalent_to)
        retrieved_new = test_session.query(Subject).filter(Subject.code == "MAT101").first()
        assert len(retrieved_new.equivalent_to) == 1
        assert retrieved_new.equivalent_to[0].code == "MAT001"
    
    def test_complex_relationships(self, test_session):
        """Test complex subject relationships."""
        # Create subjects with various relationships
        subjects = [
            Subject(code="MAT001", name="Cálculo 1", type="DISCIPLINA", credits=6),
            Subject(code="MAT002", name="Cálculo 2", type="DISCIPLINA", credits=6),
            Subject(code="FIS001", name="Física 1", type="DISCIPLINA", credits=4),
            Subject(code="FIS002", name="Física 2", type="DISCIPLINA", credits=4),
            Subject(code="LAB001", name="Lab Física 1", type="ATIVIDADE", credits=2)
        ]
        
        # Set up relationships
        subjects[1].prerequisites.append(subjects[0])  # Calc 2 requires Calc 1
        subjects[2].prerequisites.append(subjects[0])  # Physics 1 requires Calc 1
        subjects[3].prerequisites.append(subjects[1])  # Physics 2 requires Calc 2
        subjects[3].prerequisites.append(subjects[2])  # Physics 2 requires Physics 1
        subjects[4].co_requisite_code = subjects[2].code  # Lab is co-requisite with Physics 1
        
        test_session.add_all(subjects)
        test_session.commit()
        
        # Verify complex relationships
        phys2 = test_session.query(Subject).filter(Subject.code == "FIS002").first()
        assert len(phys2.prerequisites) == 2
        
        calc1 = test_session.query(Subject).filter(Subject.code == "MAT001").first()
        assert len(calc1.prerequisite_for) == 2  # Required by Calc 2 and Physics 1
        
        lab = test_session.query(Subject).filter(Subject.code == "LAB001").first()
        assert lab.co_requisite.code == "FIS001"
    
    def test_subject_valid_types(self, test_session):
        """Test that valid types are accepted for the 'type' field."""
        valid_types = ["DISCIPLINA", "ATIVIDADE", "BLOCO", "MÓDULO"]

        for valid_type in valid_types:
            subject = Subject(code="TEST001", name="Test Subject", type=valid_type, credits=3)
            test_session.add(subject)
            test_session.commit()
            test_session.delete(subject)
            test_session.commit()

    def test_subject_invalid_types(self, test_session):
        """Test that invalid types raise an error for the 'type' field."""
        invalid_types = ["INVALID", "", "MANDATORY"]

        for invalid_type in invalid_types:
            with pytest.raises(ValueError):
                Subject(code="TEST002", name="Test Subject", type=invalid_type, credits=3)
            
        # Test None separately
        with pytest.raises(ValueError):
            Subject(code="TEST003", name="Test Subject", type=None, credits=3)
