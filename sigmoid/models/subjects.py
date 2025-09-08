from sqlalchemy import Column, String, Integer, Text, ForeignKey, Table, Enum
from sqlalchemy.orm import relationship, validates
from typing import List, Optional
from ..database import Base

# Association tables for many-to-many relationships
prerequisites_table = Table(
    'prerequisites',
    Base.metadata,
    Column('subject_code', String(10), ForeignKey('subjects.code'), primary_key=True),
    Column('prerequisite_code', String(10), ForeignKey('subjects.code'), primary_key=True)
)

equivalents_table = Table(
    'equivalents', 
    Base.metadata,
    Column('subject_code', String(10), ForeignKey('subjects.code'), primary_key=True),
    Column('equivalent_code', String(10), ForeignKey('subjects.code'), primary_key=True)
)

class Subject(Base):
    __tablename__ = 'subjects'

    VALID_TYPES = ("DISCIPLINA", "ATIVIDADE", "BLOCO", "MÓDULO")

    code = Column(String(10), primary_key=True)
    name = Column(String(200), nullable=False)
    type = Column(Enum(*VALID_TYPES), nullable=False)  
    credits = Column(Integer)
    co_requisite_code = Column(String(10), ForeignKey('subjects.code'))
    syllabus = Column(Text)

    @validates('type')
    def validate_type(self, key, value):
        """Validate that the type is one of the allowed values."""
        if value not in self.VALID_TYPES:
            raise ValueError(f"Invalid type '{value}'. Must be one of: {', '.join(self.VALID_TYPES)}")
        return value

    # Relationships
    co_requisite = relationship("Subject", remote_side=[code], backref="co_requisite_for")

    prerequisites = relationship(
        "Subject",
        secondary=prerequisites_table,
        primaryjoin=code == prerequisites_table.c.subject_code,
        secondaryjoin=code == prerequisites_table.c.prerequisite_code,
        backref="prerequisite_for"
    )

    equivalents = relationship(
        "Subject",
        secondary=equivalents_table,
        primaryjoin=code == equivalents_table.c.subject_code,
        secondaryjoin=code == equivalents_table.c.equivalent_code,
        backref="equivalent_to"
    )

    def __repr__(self):
        return f"<Subject(code='{self.code}', name='{self.name}')>"