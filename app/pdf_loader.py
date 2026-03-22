import requests
from pypdf import PdfReader
import os

class PDFLoader:
    def load_pdf(self, source):
        """Load PDF from file path or URL"""
        if source.startswith('http'):
            return self._load_from_url(source)
        else:
            return self._load_from_file(source)
    
    def _load_from_file(self, filepath):
        """Load PDF from local file"""
        try:
            reader = PdfReader(filepath)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error loading PDF file {filepath}: {str(e)}")
    
    def _load_from_url(self, url):
        """Load PDF from URL"""
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Save temporarily
            temp_path = "temp_pdf.pdf"
            with open(temp_path, 'wb') as f:
                f.write(response.content)
            
            # Extract text
            text = self._load_from_file(temp_path)
            
            # Clean up
            os.remove(temp_path)
            
            return text
        except Exception as e:
            raise Exception(f"Error loading PDF from URL {url}: {str(e)}")