import pytest
import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.db.session import Base
from backend.app.db.models import Applicant, Application, Prediction, Score, Explanation, FairnessResult
from backend.app.services.db_service import DBService

# In-memory SQLite engine for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

def test_create_and_get_applicant(db_session):
    service = DBService()
    payload = {
        "applicant_id": "APP_DB_TEST_01",
        "age": 30,
        "gender": "Female",
        "region": "Urban",
        "income_bracket": "Lower-Middle",
        "monthly_income": 600.0
    }
    
    applicant = service.create_or_get_applicant(db_session, payload)
    assert applicant.id is not None
    assert applicant.applicant_id == "APP_DB_TEST_01"
    
    retrieved = service.get_applicant_by_applicant_id(db_session, "APP_DB_TEST_01")
    assert retrieved is not None
    assert retrieved.id == applicant.id

def test_full_application_score_persistence_and_history(db_session):
    service = DBService()
    
    applicant_payload = {
        "applicant_id": "APP_HIST_TEST_01",
        "age": 42,
        "gender": "Male",
        "region": "Rural",
        "income_bracket": "Low",
        "monthly_income": 350.0
    }
    
    # 1. Create Applicant
    applicant = service.create_or_get_applicant(db_session, applicant_payload)
    
    # 2. Create Application
    fin_payload = {
        "utility_bill_count": 10.0,
        "utility_on_time_count": 8.0,
        "mobile_recharge_count": 15,
        "recharge_consistency": 0.75,
        "monthly_transaction_count": 20,
        "monthly_transaction_volume": 300.0,
        "transaction_volatility": 0.25,
        "business_months": 12,
        "inventory_purchase_frequency": 2,
        "income_growth": 0.05,
        "repayment_history": 0.80
    }
    app_obj = service.create_application(db_session, applicant.id, fin_payload)
    assert app_obj.id is not None
    
    # 3. Save Prediction, Score, Explanation
    score_res = {
        "repayment_probability": 0.825,
        "creditbridge_score": 795,
        "risk_category": "Low Risk",
        "recommendation": "Auto-Approve",
        "explanation": {
            "top_positive_factors": ["Strong utility punctuality"],
            "top_negative_factors": ["Short business tenure"],
            "feature_contributions": {"utility_payment_streak": 0.35},
            "causality_disclaimer": "Academic research prototype."
        }
    }
    
    pred, score, exp = service.save_prediction_score_explanation(db_session, app_obj.id, score_res)
    assert pred.repayment_probability == 0.825
    assert score.creditbridge_score == 795
    assert score.risk_category == "Low Risk"
    assert exp.top_positive_factors == ["Strong utility punctuality"]
    
    # 4. Test Score History Retrieval
    history = service.get_applicant_score_history(db_session, "APP_HIST_TEST_01")
    assert len(history) == 1
    assert history[0]["score"] == 795
    assert history[0]["risk_category"] == "Low Risk"
