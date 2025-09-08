"""
Models package for SIGAA Scrapping application.
"""
from .subjects import Subject, prerequisites_table, equivalents_table

__all__ = [
    'Subject',
    'prerequisites_table',
    'equivalents_table'
]
