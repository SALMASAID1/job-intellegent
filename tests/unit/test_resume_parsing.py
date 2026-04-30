"""
Unit Tests — Resume Parsing Service (Milestone 6)

This suite validates text extraction from various formats and the 
skill extraction logic (both regex and AI-enhanced).
"""

import pytest
import io
from unittest.mock import patch, MagicMock
from api.services.resume_parsing import extract_text, extract_skills, parse_resume_upload
from fastapi import UploadFile

class TestTextExtraction:
    def test_extract_text_txt(self):
        content = b"Data Engineer with Python and SQL"
        text = extract_text(content, "resume.txt")
        assert "Data Engineer" in text
        assert "Python" in text

    def test_extract_text_unsupported(self):
        with pytest.raises(ValueError, match="Unsupported file extension"):
            extract_text(b"some content", "resume.exe")

    @patch("pypdf.PdfReader")
    def test_extract_text_pdf_mock(self, mock_reader):
        # Mocking PdfReader to avoid actual PDF deps in unit tests if possible 
        # but the project has pypdf installed.
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "PDF Content"
        mock_reader.return_value.pages = [mock_page]
        
        text = extract_text(b"%PDF-1.4", "resume.pdf")
        assert text == "PDF Content"

class TestSkillExtraction:
    def test_extract_skills_simple(self):
        # Assuming the lru_cache is cleared or loaded with mock data in conftest
        # But here we use the real patterns.
        text = "I am a Data Engineer skilled in Python, SQL and Docker."
        skills = extract_skills(text)
        
        # Normalize to lower case as per service implementation logic
        assert "python" in [s.lower() for s in skills]
        assert "sql" in [s.lower() for s in skills]
        assert "docker" in [s.lower() for s in skills]

    @pytest.mark.anyio
    async def test_parse_resume_upload_with_gemini(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "fake-api-key"}):
            with patch("google.generativeai.GenerativeModel") as mock_model_class:
                with patch("google.generativeai.configure") as mock_configure:
                    # Setup mocks
                    mock_model = MagicMock()
                    mock_model_class.return_value = mock_model
                    
                    mock_response = MagicMock()
                    mock_response.text = '{"skills": ["airflow", "spark"], "title_preference": "Data Lead", "location": "Paris"}'
                    mock_model.generate_content.return_value = mock_response
                    
                    # Test 
                    mock_file = MagicMock(spec=UploadFile)
                    mock_file.filename = "resume.txt"
                    mock_file.content_type = "text/plain"
                    mock_file.read.return_value = b"Heavy Data Specialist"
                    
                    result = await parse_resume_upload(mock_file)
                    
                    assert "airflow" in [s.lower() for s in result.skills]
                    assert result.title_preference == "Data Lead"
                    assert result.location == "Paris"
