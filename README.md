# Rag-Pdf-Assistant
# RAG PDF Assistant

A locally hosted Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask questions about their content using natural language.

The application retrieves relevant information from uploaded documents using semantic search and generates context-aware answers using a locally running Large Language Model (LLM).

## Features

- **PDF Upload:** Upload PDF documents through an interactive Streamlit interface.
- **PDF Text Extraction:** Extract text from PDFs using PyMuPDF.
- **Text Cleaning:** Normalize and clean extracted text.
- **Text Chunking:** Split documents into smaller overlapping chunks.
- **Vector Embeddings:** Generate semantic embeddings using BAAI/bge-small-en-v1.5.
- **Vector Database:** Store and retrieve document embeddings using Qdrant.
- **Semantic Search:** Retrieve relevant document chunks based on user queries.
- **LLM Integration:** Generate answers using Llama 3.2 3B through Ollama.
- **Document Management:** View uploaded documents and delete them.
- **REST API:** Backend developed using FastAPI.
- **Interactive Frontend:** User interface developed using Streamlit.
- **Local Execution:** Run the complete application locally without relying on a paid LLM API.

## Architecture

```text
                 User
                  |
                  v
           Streamlit Frontend
                  |
                  v
             FastAPI Backend
                  |
          +-------+-------+
          |               |
          v               v
       PDF Upload      User Query
          |               |
          v               v
      PyMuPDF          BGE Embedding
          |               |
          v               v
     Text Cleaning      Qdrant
          |               |
          v               v
      Chunking       Relevant Chunks
          |               |
          v               v
     BGE Embeddings  Prompt Construction
          |               |
          v               v
        Qdrant       Ollama / Llama 3.2
                          |
                          v
                    Generated Answer
                          |
                          v
                    Streamlit UI
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| PDF Processing | PyMuPDF |
| Text Chunking | LangChain Text Splitters |
| Embedding Model | BAAI/bge-small-en-v1.5 |
| Vector Database | Qdrant |
| Large Language Model | Llama 3.2 3B |
| LLM Runtime | Ollama |
| API Testing | Swagger UI |

## Project Structure

```text
rag-pdf-assistant/
│
├── database/
│   └── qdrant.py
│
├── frontend/
│   └── app.py
│
├── generation/
│   ├── llm.py
│   └── prompt.py
│
├── ingestion/
│   ├── loader.py
│   ├── cleaner.py
│   ├── chunker.py
│   ├── embedding_model.py
│   └── embedder.py
│
├── retrieval/
│   └── search.py
│
├── Documents/
│   └── PDFs/
│
├── uploads/
│
├── main.py
├── rag_pipeline.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/rag-pdf-assistant.git

cd rag-pdf-assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate it:

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Qdrant

Install Docker Desktop and start it.

Run:

```bash
docker run -d \
  --name qdrant \
  -p 6333:6333 \
  -p 6334:6334 \
  -v qdrant_storage:/qdrant/storage \
  qdrant/qdrant
```

Qdrant dashboard:

http://localhost:6333/dashboard

### 5. Install and configure Ollama

Download Ollama:

https://ollama.com/

Pull the LLM:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running locally.

### 6. Start the FastAPI backend

From the project root:

```bash
uvicorn main:app --reload
```

Backend:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Frontend:

http://localhost:8501

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Backend health check |
| POST | `/upload` | Upload and process PDF |
| POST | `/ask` | Ask questions about documents |
| GET | `/documents` | List uploaded documents |
| DELETE | `/documents/{filename}` | Delete a document |

## How It Works

1. A user uploads a PDF through the Streamlit frontend.
2. FastAPI receives the uploaded document.
3. PyMuPDF extracts text from the PDF.
4. Extracted text is cleaned and divided into overlapping chunks.
5. BGE generates vector embeddings for each chunk.
6. Qdrant stores the vectors along with document metadata.
7. When a user asks a question, the embedding model converts the query into a vector.
8. Qdrant retrieves the most relevant document chunks.
9. The retrieved context and user question are combined into a prompt.
10. Llama 3.2 generates an answer using the retrieved context.
11. The answer is returned to the frontend.

## Current Limitations

- Supports text-based PDFs; scanned PDFs require OCR.
- Runs locally and requires the necessary services to be running.
- Answer quality depends on document quality and retrieval relevance.
- Large PDF processing can require significant memory and time.
- No authentication or multi-user access control is currently implemented.

## Future Improvements

- Hybrid search using dense retrieval and BM25.
- Cross-encoder reranking.
- Query rewriting and multi-query retrieval.
- Streaming LLM responses.
- Retrieval and generation performance optimization.
- RAG evaluation using RAGAS.
- Authentication and production deployment.
- Improved document ingestion and processing.

## License

This project is available under the MIT License. Add a `LICENSE` file if you intend to distribute it under that license.

---

**Built with Python, FastAPI, Streamlit, Qdrant, and Ollama.**
