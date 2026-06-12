import os
import pdfplumber
from PIL import Image
import pytesseract

from db_ops import insert_document


# ---------------------------
# Detect readability
# ---------------------------
def detect_file_readability(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    return ext in [".txt", ".pdf", ".docx", ".csv", ".json", ".html", ".md"]


# ---------------------------
# Extract PDF text
# ---------------------------
def extract_pdf(file_path):
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception:
        pass
    return text


# ---------------------------
# Extract Image OCR
# ---------------------------
def extract_image(file_path):
    try:
        img = Image.open(file_path)
        return pytesseract.image_to_string(img)
    except Exception:
        return ""


# ---------------------------
# Extract general text
# ---------------------------
def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_pdf(file_path)

    elif ext in [".png", ".jpg", ".jpeg", ".tiff", ".bmp"]:
        return extract_image(file_path)

    else:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            return ""


# ---------------------------
# MAIN FUNCTION (IMPORTANT)
# ---------------------------
def process_file(file_path, output_format="txt",
                 custom_name="", tags="", description="",
                 force_ocr=False):

    filename = os.path.basename(file_path)

    # Decide extraction method
    readable = detect_file_readability(file_path)

    if force_ocr:
        text = extract_image(file_path)
        method = "OCR"
    else:
        if readable:
            text = extract_text(file_path)
            method = "DIRECT"
        else:
            text = extract_image(file_path)
            method = "OCR"

    # Save into DB
    doc_id = insert_document(
        name=filename,
        custom_name=custom_name,
        path=file_path,
        original_format=filename.split(".")[-1],
        is_machine_readable=readable,
        readable=True,
        extracted_text_path="",
        output_format=output_format,
        output_path="",
        processing_method=method,
        file_size=os.path.getsize(file_path),
        word_count=len(text.split()),
        tags=tags,
        description=description,
        extracted_text=text
    )

    return {
        "doc_id": doc_id,
        "readable": True,
        "word_count": len(text.split()),
        "output_format": output_format
    }