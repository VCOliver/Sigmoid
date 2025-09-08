"""
Repository pattern for Subject model operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..models.subjects import Subject


class SubjectRepository:
    """Repository for Subject database operations."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, subject: Subject) -> Subject:
        """
        Create a new subject in the database.
        
        Args:
            subject: Subject instance to create
            
        Returns:
            Created subject instance
            
        Raises:
            IntegrityError: If subject code already exists
        """
        try:
            # Check if object is already in session
            if subject in self.session:
                self.session.expunge(subject)
            
            self.session.add(subject)
            self.session.commit()
            self.session.refresh(subject)
            return subject
        except IntegrityError:
            self.session.rollback()
            raise
    
    def get_by_code(self, code: str) -> Optional[Subject]:
        """
        Get a subject by its code.
        
        Args:
            code: Subject code
            
        Returns:
            Subject instance if found, None otherwise
        """
        return self.session.query(Subject).filter(Subject.code == code).first()
    
    def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[Subject]:
        """
        Get all subjects with optional pagination.
        
        Args:
            limit: Maximum number of subjects to return
            offset: Number of subjects to skip
            
        Returns:
            List of subject instances
        """
        query = self.session.query(Subject).offset(offset)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_by_name_pattern(self, pattern: str) -> List[Subject]:
        """
        Get subjects by name pattern (case-insensitive).
        
        Args:
            pattern: Pattern to search for in subject names
            
        Returns:
            List of matching subject instances
        """
        return self.session.query(Subject).filter(
            Subject.name.ilike(f"%{pattern}%")
        ).all()
    
    def get_by_type(self, subject_type: str) -> List[Subject]:
        """
        Get subjects by type.
        
        Args:
            subject_type: Type of subject to filter by
            
        Returns:
            List of subject instances
        """
        return self.session.query(Subject).filter(Subject.type == subject_type).all()
    
    def get_by_credits(self, credits: int) -> List[Subject]:
        """
        Get subjects by credit amount.
        
        Args:
            credits: Number of credits to filter by
            
        Returns:
            List of subject instances
        """
        return self.session.query(Subject).filter(Subject.credits == credits).all()
    
    def update(self, subject: Subject) -> Subject:
        """
        Update an existing subject.
        
        Args:
            subject: Subject instance with updated data
            
        Returns:
            Updated subject instance
        """
        self.session.merge(subject)
        self.session.commit()
        return subject
    
    def delete(self, code: str) -> bool:
        """
        Delete a subject by code.
        
        Args:
            code: Subject code to delete
            
        Returns:
            True if deleted, False if not found
        """
        subject = self.get_by_code(code)
        if subject:
            self.session.delete(subject)
            self.session.commit()
            return True
        return False
    
    def get_prerequisites_for(self, code: str) -> List[Subject]:
        """
        Get all prerequisites for a given subject.
        
        Args:
            code: Subject code
            
        Returns:
            List of prerequisite subjects
        """
        subject = self.get_by_code(code)
        return subject.prerequisites if subject else []
    
    def get_subjects_requiring(self, code: str) -> List[Subject]:
        """
        Get all subjects that require the given subject as prerequisite.
        
        Args:
            code: Subject code
            
        Returns:
            List of subjects that require this as prerequisite
        """
        subject = self.get_by_code(code)
        return subject.prerequisite_for if subject else []
    
    def get_equivalents_for(self, code: str) -> List[Subject]:
        """
        Get all equivalent subjects for a given subject.
        
        Args:
            code: Subject code
            
        Returns:
            List of equivalent subjects
        """
        subject = self.get_by_code(code)
        return subject.equivalents if subject else []
    
    def add_prerequisite(self, subject_code: str, prerequisite_code: str) -> bool:
        """
        Add a prerequisite relationship between subjects.
        
        Args:
            subject_code: Code of the subject
            prerequisite_code: Code of the prerequisite subject
            
        Returns:
            True if added successfully, False otherwise
        """
        subject = self.get_by_code(subject_code)
        prerequisite = self.get_by_code(prerequisite_code)
        
        if subject and prerequisite:
            if prerequisite not in subject.prerequisites:
                subject.prerequisites.append(prerequisite)
                self.session.commit()
            return True
        return False
    
    def add_equivalent(self, subject_code: str, equivalent_code: str) -> bool:
        """
        Add an equivalence relationship between subjects.
        
        Args:
            subject_code: Code of the subject
            equivalent_code: Code of the equivalent subject
            
        Returns:
            True if added successfully, False otherwise
        """
        subject = self.get_by_code(subject_code)
        equivalent = self.get_by_code(equivalent_code)
        
        if subject and equivalent:
            if equivalent not in subject.equivalents:
                subject.equivalents.append(equivalent)
                # Add bidirectional relationship
                if subject not in equivalent.equivalents:
                    equivalent.equivalents.append(subject)
                self.session.commit()
            return True
        return False
    
    def count(self) -> int:
        """
        Get total count of subjects.
        
        Returns:
            Total number of subjects
        """
        return self.session.query(Subject).count()
