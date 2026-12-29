
from pathlib import Path
import pymupdf
import pytesseract
from PIL import Image
import io


def extract_pages(file_path: str) -> list[dict]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Document file not found")

    extension = path.suffix.lower()

    if extension == ".txt":
        return [
            {
                "page_number": None,
                "text": path.read_text(encoding="utf-8")
            }
        ]

    if extension == ".pdf":
        pages = []

        with pymupdf.open(path) as pdf:
            for page_index, page in enumerate(pdf):

                # First, try extracting the existing PDF text.
                text = page.get_text().strip()

                # If no text exists, use OCR.
                if not text:
                    pix = page.get_pixmap(dpi=200)
                    image_bytes = pix.tobytes("png")
                    image = Image.open(io.BytesIO(image_bytes))

                    text = pytesseract.image_to_string(image).strip()

                pages.append({
                    "page_number": page_index + 1,
                    "text": text
                })

        return pages

    raise ValueError("Unsupported file type")
