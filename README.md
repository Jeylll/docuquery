# DocuQuery

Upload your documents. Ask questions. Get answers with sources.

DocuQuery is a document Q&A app built with Retrieval-Augmented Generation (RAG). You upload files, ask questions in plain language, and get answers based only on your documents, with citations to the file and page.

> 🚧 **Work in progress.** I'm building this step by step as a learning project. Features and setup instructions will be added as I go.

## Planned features

- Upload PDF, DOCX, and TXT files
- Ask questions across one or all documents
- Answers with citations (file and page)
- "I couldn't find this in your documents" when the answer isn't there
- User accounts with private document libraries
- Retrieval evaluation results

## Planned tech stack

- Backend: Python, FastAPI
- Frontend: React, Vite, Tailwind CSS
- Vector search: Chroma, sentence-transformers
- LLM: free-tier API (Gemini or Groq) or a local model
- Database: SQLite, later Postgres
- Tools: Docker, GitHub Actions

## Status

- [x] Project setup
- [ ] RAG script
- [ ] FastAPI backend
- [ ] React UI
- [ ] Evaluation
- [ ] Deployment

## Author

Jay Leo Nicerio