from sqlalchemy import Column, Integer, Text, String, Float, DateTime
from sqlalchemy.sql import func
from .database import Base

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    summary = Column(Text)
    source = Column(String)
    url = Column(Text, unique=True)
    published_at = Column(DateTime)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())
    confidence_score = Column(Float)
