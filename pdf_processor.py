import fitz  # PyMuPDF
import os


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF file, page by page."""
    try:
        doc = fitz.open(pdf_path)
        pages = []
        for page_num, page in enumerate(doc):
            text = page.get_text()
            pages.append(f"\n--- Page {page_num + 1} ---\n{text}")
        doc.close()
        return ''.join(pages)
    except Exception as e:
        raise RuntimeError(f"Could not extract text from PDF: {e}")


def extract_images_from_pdf(pdf_path: str, output_folder: str = "extracted_images") -> list:
    """Extract all images from a PDF and save them to a local folder."""
    os.makedirs(output_folder, exist_ok=True)
    doc = fitz.open(pdf_path)
    image_paths = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        images = page.get_images(full=True)

        for img_index, img in enumerate(images):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]

            image_path = f"{output_folder}/page{page_num+1}_img{img_index+1}.{image_ext}"
            with open(image_path, "wb") as f:
                f.write(image_bytes)
            image_paths.append(image_path)

    doc.close()
    return image_paths

def process_pdf(pdf_path: str) -> dict:
    """
    Full PDF processing pipeline.
    Extracts both text and images from the given PDF file.
    Returns a dictionary with text content and image file paths.
    """
    print(f"Processing PDF: {pdf_path}")
    
    text = extract_text_from_pdf(pdf_path)
    image_paths = extract_images_from_pdf(pdf_path)
    
    print(f"✅ Text extracted: {len(text)} characters")
    print(f"✅ Images extracted: {len(image_paths)} images")
    
    return {
        "text": text,
        "image_paths": image_paths,
        "pdf_path": pdf_path
    }
