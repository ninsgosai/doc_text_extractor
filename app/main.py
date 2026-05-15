import os
import shutil
import requests
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Form
from sqlalchemy.orm import Session
from database import SessionLocal, Document
from utils import extract_text_from_pdf, extract_text_from_docx
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import re

app = FastAPI()

@app.post("/upload/")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(None),
    url: str = None,
    email: str = Form(...)
):
    db: Session = SessionLocal()

    # Validate input: Either file or URL must be provided, but not both
    if file and url:
        raise HTTPException(status_code=400, detail="Provide either a file or a URL, not both.")
    if not file and not url:
        raise HTTPException(status_code=400, detail="No file or URL provided.")

    is_valid_email = lambda email: bool(re.match(r'^[\w\.-]+@[a-zA-Z\d-]+\.[a-zA-Z]{2,}$', email))
    if is_valid_email(email) == False:
        raise HTTPException(status_code=400, detail="The email is invalid.")

    # Determine the file location based on input type
    if url:
        print("Processing URL:", url)
        # Handle URL input
        try:
            response = requests.get(url)
            response.raise_for_status()  # Raise an error for bad responses (4xx and 5xx)
        except requests.exceptions.RequestException as e:
            raise HTTPException(status_code=400, detail=f"Failed to download file from URL: {str(e)}")

        # Extract filename from URL
        filename = os.path.basename(url)
        file_location = f"files/{filename}"
        os.makedirs(os.path.dirname(file_location), exist_ok=True)  # Ensure the directory exists
        
        with open(file_location, "wb") as file_object:
            file_object.write(response.content)

    else:  # This means `file` is provided and `url` is None
        print("Processing uploaded file...")
        if not file.filename:
            raise HTTPException(status_code=400, detail="No valid file uploaded.")
        
        file_location = f"files/{file.filename}"
        os.makedirs(os.path.dirname(file_location), exist_ok=True)  # Ensure the directory exists
        
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)

    # Extract text based on file type
    if file_location.lower().endswith('.pdf'):
        extracted_text = extract_text_from_pdf(file_location)
    elif file_location.lower().endswith(('.doc', '.docx')):
        extracted_text = extract_text_from_docx(file_location)
    else:
        return {"error": "Unsupported file type"}

    # Store extracted text in database
    db_document = Document(filename=os.path.basename(file_location), extracted_text=extracted_text)
    db.add(db_document)
    db.commit()
    db.refresh(db_document)

    send_mail(email)

    return {"filename": os.path.basename(file_location),"success":"File Uploaded Succesfully."}

@app.get("/documents/")
async def get_uploaded_documents():
    db: Session = SessionLocal()
    
    # Query to retrieve all documents
    documents = db.query(Document).all()
    
    # Prepare response data
    document_list = [{"id": doc.id, "filename": doc.filename, "extracted_text": doc.extracted_text} for doc in documents]
    
    return {"documents": document_list}



def send_mail(recipient_email: str):
    # Set up your SMTP server and send the email
    sender_email = "mailme@yopmail.com"  # Replace with your email
    sender_password = "8p%fZ^6J3.avM9+"    # Replace with your app password or actual password if less secure apps are enabled

    # Create the email content
    subject = "Your File Has Been Uploaded"
    body = "This is a notification that your file has been uploaded successfully."

    # Create a multipart message
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject

    # Attach the body with the msg instance
    msg.attach(MIMEText(body, 'plain'))

    try:
        # Connect to the Gmail SMTP server
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()  # Upgrade the connection to secure
            server.login(sender_email, sender_password)  # Log in to your account
            server.sendmail(sender_email, recipient_email, msg.as_string())  # Send the email

        print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")