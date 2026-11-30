import pymupdf
from pathlib import Path
from ingestion.cleaner import clean_text
from ingestion.chunker import chunk_documents


# Folder containing our PDF files
PDF_FOLDER = Path(__file__).parent.parent / "documents" / "PDFs"


def load_pdf_file(file_path):
    documents = []

    doc = pymupdf.open(file_path)

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text()
        text = clean_text(text)

        if text.strip():
            documents.append({
                "text": text,
                "source": Path(file_path).name,
                "page": page_number
            })

    doc.close()

    return documents


def load_pdfs():
    documents = []

    for pdf_file in PDF_FOLDER.glob("*.pdf"):
        documents.extend(load_pdf_file(pdf_file))

    return documents


if __name__ == "__main__":
    documents = load_pdfs()

    chunks = chunk_documents(documents)

    print(f"Total pages extracted: {len(documents)}")
    print(f"Total chunks created: {len(chunks)}")

    for chunk in chunks[:3]:
        print("\nSource:", chunk["source"])
        print("Page:", chunk["page"])
        print("Chunk preview:", chunk["text"][:300])