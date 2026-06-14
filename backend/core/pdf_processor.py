import fitz  # PyMuPDF
import os
import hashlib
from PIL import Image
import io

MIN_WIDTH = 100
MIN_HEIGHT = 100
MIN_FILE_SIZE = 5000
MAX_ASPECT_RATIO = 10
MIN_ASPECT_RATIO = 0.1
COLOR_VARIANCE_THRESHOLD = 20


def _is_suspicious(image_bytes: bytes, width: int, height: int) -> bool:
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        pixels = list(img.getdata())
        r_vals = [p[0] for p in pixels[:500]]
        g_vals = [p[1] for p in pixels[:500]]
        b_vals = [p[2] for p in pixels[:500]]
        r_var = max(r_vals) - min(r_vals)
        g_var = max(g_vals) - min(g_vals)
        b_var = max(b_vals) - min(b_vals)
        if r_var < COLOR_VARIANCE_THRESHOLD and g_var < COLOR_VARIANCE_THRESHOLD and b_var < COLOR_VARIANCE_THRESHOLD:
            return True
        return False
    except Exception:
        return False


def _should_keep(image_bytes: bytes, width: int, height: int) -> tuple:
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        return False, False
    if len(image_bytes) < MIN_FILE_SIZE:
        return False, False
    aspect_ratio = width / height if height > 0 else 0
    if aspect_ratio > MAX_ASPECT_RATIO or aspect_ratio < MIN_ASPECT_RATIO:
        return False, False
    suspicious = _is_suspicious(image_bytes, width, height)
    return True, suspicious


def process_pdf(pdf_path: str, output_folder: str = "extracted_images") -> dict:
    print(f"📄 Processing PDF: {pdf_path}")

    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    try:
        doc = fitz.open(pdf_path)

        pages = []
        for page_num, page in enumerate(doc):
            text = page.get_text()
            pages.append(f"\n--- Page {page_num + 1} ---\n{text}")
        full_text = ''.join(pages)

        os.makedirs(output_folder, exist_ok=True)
        image_paths = []
        suspicious_paths = []
        seen_hashes = set()
        total_found = 0
        filtered_size = 0
        filtered_ratio = 0
        filtered_duplicate = 0

        for page_num in range(len(doc)):
            page = doc[page_num]
            images = page.get_images(full=True)

            for img_index, img in enumerate(images):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                width = base_image.get("width", 0)
                height = base_image.get("height", 0)

                total_found += 1

                img_hash = hashlib.md5(image_bytes).hexdigest()
                if img_hash in seen_hashes:
                    filtered_duplicate += 1
                    continue
                seen_hashes.add(img_hash)

                keep, suspicious = _should_keep(image_bytes, width, height)

                if not keep:
                    if width < MIN_WIDTH or height < MIN_HEIGHT or len(image_bytes) < MIN_FILE_SIZE:
                        filtered_size += 1
                    else:
                        filtered_ratio += 1
                    continue

                image_path = os.path.join(
                    output_folder,
                    f"page{page_num+1}_img{img_index+1}.{image_ext}"
                )
                with open(image_path, "wb") as f:
                    f.write(image_bytes)

                image_paths.append(image_path)
                if suspicious:
                    suspicious_paths.append(image_path)

        doc.close()

    except Exception as e:
        raise RuntimeError(f"Could not process PDF: {e}")

    print(f"✅ Text extracted: {len(full_text)} characters")
    print(f"✅ Images: {total_found} found → {len(image_paths)} kept "
          f"({filtered_size} too small, {filtered_ratio} bad ratio, "
          f"{filtered_duplicate} duplicate)")
    if suspicious_paths:
        print(f"⚠️  {len(suspicious_paths)} suspicious images flagged for model review")

    return {
        "text": full_text,
        "image_paths": image_paths,
        "suspicious_image_paths": suspicious_paths,
        "pdf_path": pdf_path
    }
