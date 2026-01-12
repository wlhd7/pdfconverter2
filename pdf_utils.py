import os
import fitz
from typing import List, Optional, Union


def collect_pdfs(source: str) -> List[str]:
    """Return list of PDF file paths. If source is file, return [file]. If directory, walk recursively."""
    source = os.path.abspath(source)
    if os.path.isfile(source):
        return [source]
    result = []
    for root, _, files in os.walk(source):
        for f in files:
            if f.lower().endswith('.pdf'):
                result.append(os.path.join(root, f))
    return result


def parse_page_range(text: str):
    """
    Parse user page range input.
    Returns either the string 'all' or a sorted list of 1-based page numbers (ints).
    Accepts formats: '全部' or 'all' -> all pages, '1,2,5-7'
    """
    if not text:
        return 'all'
    t = text.strip()
    if t in ('全部', 'all', 'ALL'):
        return 'all'
    parts = [p.strip() for p in t.split(',') if p.strip()]
    pages = set()
    for p in parts:
        if '-' in p:
            a, b = p.split('-', 1)
            try:
                a_i = int(a)
                b_i = int(b)
                if a_i <= b_i:
                    pages.update(range(a_i, b_i + 1))
            except ValueError:
                continue
        else:
            try:
                pages.add(int(p))
            except ValueError:
                continue
    if not pages:
        return 'all'
    return sorted(pages)


def convert_pdf_to_images(pdf_path: str, source_root: str, output_root: str, page_selector: Union[str, List[int]]) -> int:
    """
    Convert specified pages of a PDF to PNG images.
    - `page_selector` can be 'all' or a list of 1-based page numbers.
    - Preserves relative path from source_root when writing to output_root.
    Returns number of images written.
    """
    doc = fitz.open(pdf_path)
    page_count = doc.page_count

    # Determine pages to render (0-based indices)
    if page_selector == 'all':
        pages = list(range(page_count))
    else:
        pages = []
        for p in page_selector:
            if 1 <= p <= page_count:
                pages.append(p - 1)

    # Build output path preserving relative structure
    rel = os.path.relpath(pdf_path, start=source_root)
    rel_dir = os.path.dirname(rel)
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]

    target_dir = os.path.join(output_root, rel_dir)
    os.makedirs(target_dir, exist_ok=True)

    written = 0
    for idx in pages:
        try:
            page = doc.load_page(idx)
            mat = fitz.Matrix(2, 2)  # scale up for better resolution
            pix = page.get_pixmap(matrix=mat)
            out_name = f"{base_name}_page_{idx+1}.png"
            out_path = os.path.join(target_dir, out_name)
            pix.save(out_path)
            written += 1
        except Exception:
            # Skip page on error; calling code may want to log
            continue

    doc.close()
    return written
