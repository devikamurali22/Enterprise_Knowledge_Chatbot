# Enterprise Knowledge Assistant

A simple internal chat tool for HR/admin staff to ask questions over company documents such as resumes, project lists, and budget sheets.

---

## Overview

ABC Company has a few internal documents:

- Employee resumes (PDF or DOCX)
- Project list with descriptions (PDF)
- Budget or cost sheet (Excel or CSV)

Users can ask questions such as:

- `Who has experience with PyTorch?`
- `What was the spend on Project Alpha?`
- `Which projects is John Smith assigned to?`

The system must answer only from the documents, show citations, and say `not found in the documents` when the information is missing.

---


## The applications used:

- **Streamlit** for the simple chat interface
- **ChromaDB** as the local vector database
- **SentenceTransformers** for  embeddings
- **PDF, CSV, DOCX, XLSX loaders** for document ingestion
- **Ollama with `mistral:7b`** as the local LLM
- **RAG-based grounded answering** to reduce hallucination
- **File-level citations** for every answer

---
## Project Structure

```text
Enterprise_Knowledge_Chatbot
│
├── app.py                         # Streamlit web app
├── build_index.py                 # CLI script to build/rebuild vector index
├── query_cli.py                   # Optional terminal query interface
├── requirements.txt
├── README.md
│
├── data/
│   ├── resumes/
│   │   ├── john_smith_resume.pdf
│   │   ├── priya_nair_resume.pdf
│   │   └── maria_gomez_resume.pdf
│   ├── projects/
│   │   ├── project_list.pdf
│   │   └── project_staffing_notes.pdf
│   └── budgets/
│       ├── project_budget.csv
│       └── admin_costs.csv
│
└── src/
    ├── config.py                  # Paths and model settings
    ├── document_loader.py         # PDF/DOCX/CSV/XLSX text extraction
    ├── text_splitter.py           # Chunking logic
    ├── vector_store.py            # ChromaDB indexing and retrieval
    └── answer_engine.py           # LLM-based grounded answer logic
```

---

## Architecture Flow

```
Company Documents
       ↓
Document Loader
       ↓
Text Extraction
       ↓
Text Chunking
       ↓
Embedding Generation
       ↓
ChromaDB for Vector Store
       ↓
User Question
       ↓
Semantic Retrieval
       ↓
Context Sent to Local LLM
       ↓
Final Answer with Citations
```

##  Setup Steps

### Clone the repository

```bash
git clone https://github.com/devikamurali22/Enterprise_Knowledge_Chatbot.git
cd Enterprise_Knowledge_Chatbot
```

### Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Build the index

```bash
python build_index.py
```

This reads all files inside the `data/` folder, splits them into chunks, creates embeddings, and stores them in the local `chroma_db/` folder.

### Pull the Mistral model

```bash
ollama pull mistral:7b
```
### Run the Streamlit app

```bash
streamlit run app.py
```

---

## Embedding Choice and Why

I selected **`sentence-transformers/all-MiniLM-L6-v2`** as the embedding model.

Reasoning:

- Free and open-source
- Lightweight and suitable for local execution
- Fast enough for a small enterprise knowledge-base project
- Good at semantic similarity search
- Easy to integrate with ChromaDB
- Suitable for offline or private document processing

This approach helps keep the solution simple, cost-effective, and privacy friendly, while still providing good semantic search accuracy suitable for the project requirements. Although services from  OpenAI can offer strong performance, I believe a local embedding model is a more appropriate choice for this implementation as it avoids external API dependency and demonstrates how the system can operate fully in a self-contained environment.

Trade-off:

 The model may not be as powerful as large paid embedding APIs, but it is sufficient for a small document set with resumes, project descriptions, and budget sheets which is best suited for this case.

---



## How Citations Are Handled

During indexing, every text chunk is stored with metadata:

```text
source = original filename
path = original file path
chunk = chunk number
```

When the user asks a question:

1. ChromaDB retrieves the most relevant chunks.
2. Each chunk is passed to the LLM with its source filename.
3. The LLM is instructed to cite the source filename.
4. The answer engine validates that the final answer contains at least one real retrieved source filename.

If the answer does not include a valid citation, it is rejected and the system returns:

```text
not found in the documents
```

---
## How prevented Hallucination

### Using System Prompts
The system prompt clearly instructs the LLM:

```text
Answer ONLY using the provided document context.
Do NOT use outside knowledge.
Do NOT guess or invent names, projects, costs, skills, dates, or assignments.
```
### Information missing Handling
If the answer is not clearly found in the retrieved context, the assistant must return:

```text
not found in the documents
```
### LLM Temperature setting
The LLM is called with:

```python
temperature = 0
```

This makes responses more deterministic and less creative.

## LLM Choice and reasoning

The project uses mistral:7b

### Why Mistral 7B was selected

`mistral:7b` was selected because it provides a good balance between answer quality and local deployment.

It is suitable for this project because:

- It can run locally using Ollama
- It avoids API cost and quota issues
- It supports offline/private enterprise use cases
- It provides better reasoning and context understanding than smaller models
- It works well for RAG-based document question answering
- It gives better instruction-following quality for citation-based answers

Trade-off:

While mistral:7b requires more system resources than smaller local models, it provides better reasoning and instruction-following quality, making it a practical choice for accurate RAG-based document question answering in this project.

## What I Would Improve With More Time

If more time were available, I would improve the system by adding:

- Page-level citations for PDFs because, instead of only showing the filename, the system could show filename + page number.

- OCR support for scanned PDFs which allow the system to extract text from scanned resumes or scanned budget documents.

- Better Metadata filtering-Currently, the vector metadata stores the source filename, file path, and chunk index for retrieval and citation support. With more time, the metadata can be extended with additional fields such as file_type, page_number, document_category, or document_type to improve filtering, citation accuracy, and context-aware retrieval.

- Reranking - Add a reranker to improve retrieval quality before sending context to the LLM.

- Authentication by addinf login access for HR/admin users.

- An upload interface  
   Allow users to upload, replace, and delete files from the UI.

- Two Search Methods Combined

A. Semantic Search (60% weight)
Uses AI embeddings to understand meaning.

B. Keyword Search (40% weight)
Traditional search matching exact words.

Combining semantic search and keyword search helps balance contextual understanding with precise matching, improving overall retrieval quality.

## Sample Queries and Example Outputs

### Query 1

```text
Who has experience with PyTorch?
```

Example output:

```text
Priya Nair and Maria Gomez have experience with PyTorch (Source: [Priya_Nair_resume.docx] and [maria_gomez_resume.pdf]).
```

### Query 2

```text
What was the spend on Project Alpha?
```

Example output:

```text
The spend on Project Alpha is 32000 USD. (Source: project_budget.csv)
```

### Query 3

```text
Which projects is John Smith assigned to?
```

Example output:

```text
John Smith is assigned to Project Alpha and Project Delta (Source: John_Smith_resume.pdf, project_staffing_notes.pdf, project_list.pdf).
```

### Query 4

```text
who has experience in sales?
```

Example output:

```text
not found in the documents
```












