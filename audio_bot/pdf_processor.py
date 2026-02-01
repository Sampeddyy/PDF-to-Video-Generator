# audio_bot/pdf_processor.py
import PyPDF2

class PDFProcessor:
    @staticmethod
    def extract_text(pdf_path):
        """
        Extract text from PDF file
        """
        try:
            text = ""
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                for page in reader.pages:
                    text += page.extract_text()
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from PDF: {str(e)}")
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def count_pages(pdf_path):
        """
        Count number of pages in PDF
        """
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                return len(reader.pages)
        except Exception as e:
            print(f"Error counting PDF pages: {str(e)}")
            return 0