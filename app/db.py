from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, Text
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

engine = create_engine("sqlite:///complaints.sqlite3", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

# app/db.py  (only the class body shown)
class ComplaintRow(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    customer_email = Column(String, nullable=True)
    customer_name = Column(String, nullable=True)
    channel = Column(String, nullable=False, default="web")
    subject = Column(String, nullable=True)
    text = Column(Text, nullable=False)
    # ⬇️ rename the Python attribute to 'meta'; DB column can remain "metadata"
    meta = Column("metadata", JSON, nullable=True)
    decision = Column(JSON, nullable=False)


def init_db():
    Base.metadata.create_all(bind=engine)
