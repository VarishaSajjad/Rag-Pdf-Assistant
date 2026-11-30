
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pathlib import Path
import uuid

import pymupdf

from rag_pipeline import run_rag
from ingestion.loader import load_pdf_file
from ingestion.chunker import chunk_documents
from ingestion.embedder import generate_embeddings

from database.qdrant import (
    create_collection,
    store_embeddings,
    get_all_documents,
    delete_document
)


app = FastAPI(
    title="RAG PDF Assistant",
    description="Ask questions about your PDF documents using RAG.",
    version="1.0.0"
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

UPLOAD_FOLDER = Path(__file__).parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

MAX_FILE_SIZE = 70 * 1024 * 1024  # 10 MB
MAX_PAGES = 1000


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class QuestionRequest(BaseModel):
    question: str


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to RAG PDF Assistant API"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# ASK QUESTION
# --------------------------------------------------

@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    # Validate question
    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        answer = run_rag(question)

        return {
            "question": question,
            "answer": answer
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to process your question. Please try again."
        )


# --------------------------------------------------
# UPLOAD PDF
# --------------------------------------------------

@app.post("/upload")
def upload_pdf(file: UploadFile = File(...)):

    file_path = None

    try:

        # 1. Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is missing."
            )

        # Normalize filename and remove path components
        original_filename = Path(
            file.filename.replace("\\", "/")
        ).name.strip()

        if not original_filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename."
            )

        # 2. Validate file extension
        if not original_filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        # 3. Prevent duplicate document uploads
        existing_documents = get_all_documents()

        for document in existing_documents:
            if document["filename"].lower() == original_filename.lower():
                raise HTTPException(
                    status_code=409,
                    detail="A document with this filename already exists."
                )

        # 4. Generate unique temporary filename
        unique_filename = f"{uuid.uuid4()}_{original_filename}"

        file_path = UPLOAD_FOLDER / unique_filename

        # 5. Stream file and enforce size limit
        total_size = 0

        with open(file_path, "wb") as buffer:

            while True:

                chunk = file.file.read(1024 * 1024)  # Read 1 MB

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="PDF exceeds the maximum allowed size of 10 MB."
                    )

                buffer.write(chunk)

        # 6. Validate empty file
        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        # 7. Validate PDF file signature
        with open(file_path, "rb") as buffer:
            file_header = buffer.read(5)

        if file_header != b"%PDF-":
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        # 8. Validate PDF integrity and page count
        try:

            pdf = pymupdf.open(file_path)

            try:

                if not pdf.is_pdf:
                    raise HTTPException(
                        status_code=400,
                        detail="Uploaded file is not a valid PDF."
                    )

                if pdf.page_count == 0:
                    raise HTTPException(
                        status_code=400,
                        detail="PDF contains no pages."
                    )

                if pdf.page_count > MAX_PAGES:
                    raise HTTPException(
                        status_code=400,
                        detail=f"PDF exceeds the maximum limit of {MAX_PAGES} pages."
                    )

            finally:
                pdf.close()

        except HTTPException:
            raise

        except Exception:
            raise HTTPException(
                status_code=400,
                detail="PDF is corrupted or cannot be opened."
            )

        # 9. Extract text
        try:

            documents = load_pdf_file(file_path)

        except Exception:
            raise HTTPException(
                status_code=422,
                detail="Failed to extract text from the PDF."
            )

        # 10. Validate extracted content
        if not documents:

            raise HTTPException(
                status_code=422,
                detail="PDF contains no readable text."
            )

        # Use original filename in metadata
        for document in documents:
            document["source"] = original_filename

        # 11. Chunk extracted documents
        try:

            chunks = chunk_documents(documents)

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Failed to chunk the extracted PDF text."
            )

        # 12. Validate chunks
        if not chunks:

            raise HTTPException(
                status_code=422,
                detail="No chunks were generated from the PDF."
            )

        # 13. Generate embeddings
        try:

            embeddings = generate_embeddings(chunks)

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate embeddings."
            )

        # 14. Validate embeddings
        if len(embeddings) != len(chunks):

            raise HTTPException(
                status_code=500,
                detail="Embedding count does not match chunk count."
            )

        # 15. Initialize Qdrant collection
        try:

            create_collection()

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Failed to initialize vector database."
            )

        # 16. Store chunks and embeddings
        try:

            store_embeddings(chunks, embeddings)

        except Exception:

            # Rollback: attempt to remove partially stored chunks
            try:

                delete_document(original_filename)

                print(
                    f"Rollback completed for: {original_filename}"
                )

            except Exception as rollback_error:

                print(
                    f"Rollback failed: {rollback_error}"
                )

            raise HTTPException(
                status_code=500,
                detail="Failed to store document embeddings. Rollback attempted."
            )

        # 17. Return success response
        return {
            "message": "PDF uploaded and processed successfully!",
            "filename": original_filename,
            "pages_extracted": len(documents),
            "chunks_created": len(chunks)
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing the PDF."
        )

    finally:

        # 18. Clean up temporary uploaded file
        if file_path and file_path.exists():

            try:
                file_path.unlink()

            except OSError:
                pass

        # 19. Close upload stream
        file.file.close()


# --------------------------------------------------
# LIST DOCUMENTS
# --------------------------------------------------

@app.get("/documents")
def list_documents():

    try:

        documents = get_all_documents()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve documents."
        )


# --------------------------------------------------
# DELETE DOCUMENT
# --------------------------------------------------

@app.delete("/documents/{filename}")
def remove_document(filename: str):

    try:

        documents = get_all_documents()

        # Check whether document exists
        document_exists = any(
            document["filename"] == filename
            for document in documents
        )

        if not document_exists:

            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        result = delete_document(filename)

        return result

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document."
        )
