import os
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Define the path for the database
db_directory = "db"
db_file = "test.db"
DATABASE_URL = f"sqlite:///{os.path.join(db_directory, db_file)}"  # Use SQLite for simplicity

# Create the directory if it does not exist
if not os.path.exists(db_directory):
    os.makedirs(db_directory)

# Create SQLAlchemy engine and session
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Define your Document model
class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    extracted_text = Column(Text)

# Create all tables in the database (if they don't exist)
Base.metadata.create_all(bind=engine)
