"""
Read a resume file.
"""

from src.config import RESUME_FILE_TYPES
from src.core.models import InputError
from src.utils.file_handler import read_document

MIN_RESUME_WORDS = 40


def parse_resume(file_name, data):
    """
    Read a resume (PDF or DOCX) and return a DocumentText.

    Raises InputError if the file can't be read or is too short to analyse.
    """
    resume = read_document(file_name, data, RESUME_FILE_TYPES)

    if resume.word_count < MIN_RESUME_WORDS:
        raise InputError(
            f"We could only read {resume.word_count} words from your resume. "
            "If it's mostly images or text boxes, try exporting a simpler version as PDF."
        )

    return resume
