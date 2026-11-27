import io
from typing import Tuple, Optional
from pypdf import PdfReader

class PDFExtractor:
    def extract_text(self, pdf_bytes: bytes) -> Tuple[str, bool, Optional[str]]:
        """
        Extracts selectable text from PDF bytes using pypdf.
        Returns:
            (extracted_text, is_scanned, error_message)
        """
        if not pdf_bytes or len(pdf_bytes) == 0:
            return "", True, "Unable to read this document. File is empty."

        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            text_pages = []
            
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text_pages.append(page_text)
                
            full_text = "\n".join(text_pages).strip()
            
            # Detect scanned PDFs (zero or minimal selectable text)
            if len(full_text) < 15:
                return full_text, True, "We couldn't read this document. Please upload a clearer PDF."

            return full_text, False, None

        except Exception as err:
            return "", True, f"We couldn't read this document: {str(err)}"

pdf_extractor = PDFExtractor()
