# AI-Powered Document RAG System Using Ollama

## Project Overview

This project is an AI-powered document question-answering application built using Retrieval-Augmented Generation (RAG), Ollama, and Python.

The system allows users to upload documents and ask questions in natural language. It retrieves relevant information from the uploaded documents and generates accurate, context-aware answers using a locally hosted Large Language Model.

## Features

* Upload and process PDF documents
* Extract text from uploaded files
* Split document text into smaller chunks
* Generate embeddings for document content
* Store embeddings in a vector database
* Retrieve relevant information based on user questions
* Generate answers using Ollama
* Run the Large Language Model locally
* Improve privacy by avoiding external AI APIs

## Technologies Used

* Python
* Ollama
* Retrieval-Augmented Generation
* Large Language Models
* LangChain
* Streamlit
* ChromaDB
* PyPDF

## How It Works

1. The user uploads a PDF document.
2. The application extracts text from the document.
3. The text is divided into smaller chunks.
4. Embeddings are created for each text chunk.
5. The embeddings are stored in a vector database.
6. The user asks a question about the document.
7. The system retrieves the most relevant text chunks.
8. Ollama generates an answer using the retrieved context.

## Project Workflow

```text
Document Upload
      ↓
Text Extraction
      ↓
Text Chunking
      ↓
Embedding Generation
      ↓
Vector Database
      ↓
User Question
      ↓
Relevant Context Retrieval
      ↓
Ollama LLM
      ↓
Generated Answer
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/AI-Powered-Document-RAG-System-Using-Ollama.git
```

### 2. Open the project folder

```bash
cd AI-Powered-Document-RAG-System-Using-Ollama
```

### 3. Install the required libraries

```bash
pip install -r requirements.txt
```

### 4. Install an Ollama model

```bash
ollama pull llama3
```

### 5. Run the application

```bash
streamlit run app.py
```

## Use Cases

* Asking questions about research papers
* Analyzing business documents
* Searching technical documentation
* Reviewing educational materials
* Creating a private document assistant

## Future Improvements

* Support multiple document uploads
* Add support for Word and text files
* Display source citations and page numbers
* Add conversation history
* Improve document retrieval accuracy
* Add user authentication
* Deploy the application using Docker

## Author

**ABHIRAM** GOUD 

GitHub: https://github.com/abhigoud8
