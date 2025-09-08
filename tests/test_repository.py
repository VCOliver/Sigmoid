"""
Tests for SubjectRepository.
"""
import pytest
from sqlalchemy.exc import IntegrityError
from sigaa_scrapping.models import Subject


class TestSubjectRepository:
    """Test the SubjectRepository class."""
    
    def test_create_subject(self, subject_repository, sample_subject):
        """Test creating a subject through repository."""
        created = subject_repository.create(sample_subject)
        
        assert created.code == "MAT001"
        assert created.name == "Cálculo 1"
        assert created.type == "DISCIPLINA"
        assert created.credits == 6
    
    def test_create_duplicate_subject(self, subject_repository, sample_subject):
        """Test creating duplicate subject raises IntegrityError."""
        subject_repository.create(sample_subject)
        
        # Clear the session to avoid identity conflicts 
        subject_repository.session.expunge_all()
        
        # Create a completely new Subject instance with the same code
        duplicate = Subject(
            code="MAT001",
            name="Another Calculus", 
            type="ATIVIDADE",
            credits=4
        )
        
        with pytest.raises(IntegrityError):
            subject_repository.create(duplicate)
    
    def test_get_by_code(self, subject_repository, sample_subject):
        """Test retrieving subject by code."""
        subject_repository.create(sample_subject)
        
        retrieved = subject_repository.get_by_code("MAT001")
        assert retrieved is not None
        assert retrieved.code == "MAT001"
        assert retrieved.name == "Cálculo 1"
        
        # Test non-existent code
        non_existent = subject_repository.get_by_code("NONEXISTENT")
        assert non_existent is None
    
    def test_get_all(self, subject_repository, sample_subjects):
        """Test retrieving all subjects."""
        # Create multiple subjects
        for subject in sample_subjects:
            subject_repository.create(subject)
        
        all_subjects = subject_repository.get_all()
        assert len(all_subjects) == 4
        
        codes = {s.code for s in all_subjects}
        expected_codes = {"MAT001", "MAT002", "FIS001", "INF001"}
        assert codes == expected_codes
    
    def test_get_all_with_pagination(self, subject_repository, sample_subjects):
        """Test retrieving subjects with pagination."""
        # Create multiple subjects
        for subject in sample_subjects:
            subject_repository.create(subject)
        
        # Test limit
        limited = subject_repository.get_all(limit=2)
        assert len(limited) == 2
        
        # Test offset
        offset_subjects = subject_repository.get_all(limit=2, offset=2)
        assert len(offset_subjects) == 2
        
        # Ensure different subjects returned
        limited_codes = {s.code for s in limited}
        offset_codes = {s.code for s in offset_subjects}
        assert limited_codes != offset_codes
    
    def test_get_by_name_pattern(self, subject_repository, sample_subjects):
        """Test retrieving subjects by name pattern."""
        for subject in sample_subjects:
            subject_repository.create(subject)
        
        # Search for "Cálculo"
        calculus_subjects = subject_repository.get_by_name_pattern("Cálculo")
        assert len(calculus_subjects) == 2
        
        codes = {s.code for s in calculus_subjects}
        assert codes == {"MAT001", "MAT002"}
        
        # Search case-insensitive
        intro_subjects = subject_repository.get_by_name_pattern("introdução")
        assert len(intro_subjects) == 1
        assert intro_subjects[0].code == "INF001"
        
        # Search for non-existent pattern
        non_existent = subject_repository.get_by_name_pattern("Chemistry")
        assert len(non_existent) == 0
    
    def test_get_by_type(self, subject_repository, sample_subjects):
        """Test retrieving subjects by type."""
        for subject in sample_subjects:
            subject_repository.create(subject)
        
        disciplina_subjects = subject_repository.get_by_type("DISCIPLINA")
        assert len(disciplina_subjects) == 4
        
        # Test non-existent type
        atividade_subjects = subject_repository.get_by_type("ATIVIDADE")
        assert len(atividade_subjects) == 0
    
    def test_get_by_credits(self, subject_repository, sample_subjects):
        """Test retrieving subjects by credits."""
        for subject in sample_subjects:
            subject_repository.create(subject)
        
        six_credit_subjects = subject_repository.get_by_credits(6)
        assert len(six_credit_subjects) == 2
        
        codes = {s.code for s in six_credit_subjects}
        assert codes == {"MAT001", "MAT002"}
        
        four_credit_subjects = subject_repository.get_by_credits(4)
        assert len(four_credit_subjects) == 2
        
        codes = {s.code for s in four_credit_subjects}
        assert codes == {"FIS001", "INF001"}
    
    def test_update_subject(self, subject_repository, sample_subject):
        """Test updating a subject."""
        created = subject_repository.create(sample_subject)
        
        # Update subject
        created.name = "Cálculo Diferencial"
        created.credits = 8
        
        updated = subject_repository.update(created)
        
        assert updated.name == "Cálculo Diferencial"
        assert updated.credits == 8
        
        # Verify in database
        retrieved = subject_repository.get_by_code("MAT001")
        assert retrieved.name == "Cálculo Diferencial"
        assert retrieved.credits == 8
    
    def test_delete_subject(self, subject_repository, sample_subject):
        """Test deleting a subject."""
        subject_repository.create(sample_subject)
        
        # Verify subject exists
        assert subject_repository.get_by_code("MAT001") is not None
        
        # Delete subject
        deleted = subject_repository.delete("MAT001")
        assert deleted is True
        
        # Verify subject no longer exists
        assert subject_repository.get_by_code("MAT001") is None
        
        # Try to delete non-existent subject
        not_deleted = subject_repository.delete("NONEXISTENT")
        assert not_deleted is False
    
    def test_count(self, subject_repository, sample_subjects):
        """Test counting subjects."""
        assert subject_repository.count() == 0
        
        for subject in sample_subjects:
            subject_repository.create(subject)
        
        assert subject_repository.count() == 4
    
    def test_add_prerequisite(self, subject_repository):
        """Test adding prerequisite relationships."""
        calc1 = Subject(code="MAT001", name="Cálculo 1", type="DISCIPLINA", credits=6)
        calc2 = Subject(code="MAT002", name="Cálculo 2", type="DISCIPLINA", credits=6)
        
        subject_repository.create(calc1)
        subject_repository.create(calc2)
        
        # Add prerequisite relationship
        result = subject_repository.add_prerequisite("MAT002", "MAT001")
        assert result is True
        
        # Verify relationship
        prerequisites = subject_repository.get_prerequisites_for("MAT002")
        assert len(prerequisites) == 1
        assert prerequisites[0].code == "MAT001"
        
        subjects_requiring = subject_repository.get_subjects_requiring("MAT001")
        assert len(subjects_requiring) == 1
        assert subjects_requiring[0].code == "MAT002"
        
        # Try to add prerequisite with non-existent subject
        result = subject_repository.add_prerequisite("NONEXISTENT", "MAT001")
        assert result is False
        
        result = subject_repository.add_prerequisite("MAT002", "NONEXISTENT")
        assert result is False
    
    def test_add_equivalent(self, subject_repository):
        """Test adding equivalent relationships."""
        old_calc = Subject(code="MAT001", name="Cálculo A", type="DISCIPLINA", credits=6)
        new_calc = Subject(code="MAT101", name="Cálculo I", type="DISCIPLINA", credits=6)
        
        subject_repository.create(old_calc)
        subject_repository.create(new_calc)
        
        # Add equivalent relationship
        result = subject_repository.add_equivalent("MAT001", "MAT101")
        assert result is True
        
        # Verify bidirectional relationship
        equivalents_old = subject_repository.get_equivalents_for("MAT001")
        assert len(equivalents_old) == 1
        assert equivalents_old[0].code == "MAT101"
        
        equivalents_new = subject_repository.get_equivalents_for("MAT101")
        assert len(equivalents_new) == 1
        assert equivalents_new[0].code == "MAT001"
        
        # Try to add equivalent with non-existent subject
        result = subject_repository.add_equivalent("NONEXISTENT", "MAT001")
        assert result is False
    
    def test_prerequisite_chain(self, subject_repository):
        """Test complex prerequisite chains."""
        subjects = [
            Subject(code="MAT001", name="Cálculo 1", type="DISCIPLINA", credits=6),
            Subject(code="MAT002", name="Cálculo 2", type="DISCIPLINA", credits=6),
            Subject(code="MAT003", name="Cálculo 3", type="DISCIPLINA", credits=6),
            Subject(code="FIS001", name="Física 1", type="DISCIPLINA", credits=4)
        ]
        
        for subject in subjects:
            subject_repository.create(subject)
        
        # Create prerequisite chain: MAT003 -> MAT002 -> MAT001
        subject_repository.add_prerequisite("MAT002", "MAT001")
        subject_repository.add_prerequisite("MAT003", "MAT002")
        subject_repository.add_prerequisite("FIS001", "MAT001")
        
        # Test chain
        calc3_prereqs = subject_repository.get_prerequisites_for("MAT003")
        assert len(calc3_prereqs) == 1
        assert calc3_prereqs[0].code == "MAT002"
        
        calc1_required_by = subject_repository.get_subjects_requiring("MAT001")
        assert len(calc1_required_by) == 2
        required_codes = {s.code for s in calc1_required_by}
        assert required_codes == {"MAT002", "FIS001"}
