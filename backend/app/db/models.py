import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, ForeignKey, Index, JSON
)
from sqlalchemy.orm import relationship
from backend.app.db.session import Base

class Applicant(Base):
    __tablename__ = "applicants"

    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(String(50), unique=True, index=True, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    region = Column(String(30), nullable=False)
    income_bracket = Column(String(30), nullable=False)
    monthly_income = Column(Float, nullable=False)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)

    applications = relationship("Application", back_populates="applicant", cascade="all, delete-orphan")

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    applicant_db_id = Column(Integer, ForeignKey("applicants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Financial signals at application time
    utility_bill_count = Column(Float, nullable=True)
    utility_on_time_count = Column(Float, nullable=True)
    mobile_recharge_count = Column(Integer, nullable=False, default=0)
    recharge_consistency = Column(Float, nullable=False, default=0.0)
    monthly_transaction_count = Column(Integer, nullable=False, default=0)
    monthly_transaction_volume = Column(Float, nullable=False, default=0.0)
    transaction_volatility = Column(Float, nullable=False, default=0.0)
    business_months = Column(Integer, nullable=False, default=0)
    inventory_purchase_frequency = Column(Integer, nullable=False, default=0)
    income_growth = Column(Float, nullable=False, default=0.0)
    repayment_history = Column(Float, nullable=True)
    
    status = Column(String(30), default="evaluated", nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    applicant = relationship("Applicant", back_populates="applications")
    prediction = relationship("Prediction", back_populates="application", uselist=False, cascade="all, delete-orphan")
    score = relationship("Score", back_populates="application", uselist=False, cascade="all, delete-orphan")
    explanation = relationship("Explanation", back_populates="application", uselist=False, cascade="all, delete-orphan")

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    repayment_probability = Column(Float, nullable=False)
    model_version = Column(String(50), default="0.1.0", nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    application = relationship("Application", back_populates="prediction")

class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    creditbridge_score = Column(Integer, nullable=False, index=True)
    risk_category = Column(String(30), nullable=False)
    recommendation = Column(String(30), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    application = relationship("Application", back_populates="score")

class Explanation(Base):
    __tablename__ = "explanations"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    top_positive_factors = Column(JSON, nullable=False)
    top_negative_factors = Column(JSON, nullable=False)
    feature_contributions = Column(JSON, nullable=False)
    causality_disclaimer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    application = relationship("Application", back_populates="explanation")

class FairnessResult(Base):
    __tablename__ = "fairness_results"

    id = Column(Integer, primary_key=True, index=True)
    audit_date = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    model_name = Column(String(100), nullable=False)
    metrics_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(String(50), index=True, nullable=False)
    document_id = Column(String(50), unique=True, index=True, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    mime_type = Column(String(50), nullable=False, default="application/pdf")
    upload_status = Column(String(30), nullable=False, default="success")
    processing_status = Column(String(30), nullable=False, default="validated")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

