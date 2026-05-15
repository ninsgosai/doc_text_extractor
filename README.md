# doc_text_extractor

## Description
`doc_text_extractor` is a Python-based application designed to extract text from various document formats, including PDF and Word documents. The tool provides an easy-to-use interface for uploading documents and receiving extracted text via email notifications.

## Features
- Extract text from PDF and DOC/DOCX files.
- Upload files or provide URLs for document processing.
- Send email notifications upon successful file upload and text extraction.
- Easy integration with FastAPI for building web applications.

## Getting Started

### Installation
To get started with `doc_text_extractor`, follow these steps:

1. Clone the repository:
git clone https://gitlab.com/ninsgosai/doc_text_extractor.git
cd doc_text_extractor
text

2. Install the required dependencies:
pip install -r requirements.txt
text

### Usage
To run the application, execute the following command:
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
text

#### Example API Request
You can upload a file or provide a URL to below swagger:
http://localhost:8000/docs#/
text

### Support
For help or questions, please open an issue in the GitLab repository or contact the project maintainer.