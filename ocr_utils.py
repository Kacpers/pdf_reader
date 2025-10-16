import io
import logging
from typing import Dict, Any
import pytesseract
from PIL import Image
import fitz

logger = logging.getLogger(__name__)

def _ocr_pixmap(pixmap, lang: str = "pol+eng") -> str:
    try:
        img_data = pixmap.tobytes("png")
        image = Image.open(io.BytesIO(img_data))
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        text = pytesseract.image_to_string(
            image, 
            lang=lang,
            config='--psm 6'
        )
        
        return text.strip()
        
    except Exception as e:
        logger.error(f"Error performing OCR on pixmap: {str(e)}")
        return ""

def extract_text(file_bytes: bytes, filename: str, lang: str = "pol+eng", min_chars_page: int = 30) -> Dict[str, Any]:
    file_extension = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
    text_content = ""
    page_count = 0
    ocr_used = False
    
    try:
        if file_extension == '.pdf':
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            page_count = doc.page_count
            
            for page_num in range(page_count):
                page = doc[page_num]
                page_text = page.get_text()
                
                if len(page_text.strip()) < min_chars_page:
                    logger.info(f"Page {page_num + 1} has insufficient text, using OCR")
                    pixmap = page.get_pixmap(dpi=300)
                    page_text = _ocr_pixmap(pixmap, lang)
                    ocr_used = True
                
                if page_text.strip():
                    text_content += page_text + "\n"
            
            doc.close()
            
        else:
            try:
                image = Image.open(io.BytesIO(file_bytes))
                
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                text_content = pytesseract.image_to_string(
                    image, 
                    lang=lang,
                    config='--psm 6'
                ).strip()
                
                page_count = 1
                ocr_used = True
                
            except Exception as e:
                logger.error(f"Error processing image file {filename}: {str(e)}")
                raise
        
        return {
            "filename": filename,
            "text": text_content,
            "pages": page_count,
            "ocr_used": ocr_used
        }
        
    except Exception as e:
        logger.error(f"Error processing file {filename}: {str(e)}")
        raise
