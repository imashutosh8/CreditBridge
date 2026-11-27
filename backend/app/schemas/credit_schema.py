from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ApplicantInputSchema(BaseModel):
    applicant_id: Optional[str] = Field("APP_MANUAL_01", description="Unique applicant identifier")
    age: int = Field(35, ge=18, le=100, description="Applicant age in years")
    gender: str = Field("Female", description="Gender (Female, Male, Non-Binary)")
    region: str = Field("Urban", description="Region (Urban, Peri-Urban, Rural)")
    income_bracket: str = Field("Lower-Middle", description="Income level (Low, Lower-Middle, Middle)")
    monthly_income: float = Field(650.0, gt=0, description="Monthly income in USD")
    utility_bill_count: Optional[float] = Field(12.0, ge=0, description="Tracked utility bill count")
    utility_on_time_count: Optional[float] = Field(11.0, ge=0, description="On-time utility bill count")
    mobile_recharge_count: int = Field(22, ge=0, description="Monthly mobile airtime recharges")
    recharge_consistency: float = Field(0.85, ge=0.0, le=1.0, description="Airtime recharge consistency index")
    monthly_transaction_count: int = Field(35, ge=0, description="Monthly digital transaction count")
    monthly_transaction_volume: float = Field(520.0, ge=0.0, description="Monthly digital transaction volume in USD")
    transaction_volatility: float = Field(0.18, ge=0.0, description="Monthly transaction volume volatility")
    business_months: int = Field(36, ge=0, description="Micro-business operation tenure in months")
    inventory_purchase_frequency: int = Field(5, ge=0, description="Monthly inventory restocking frequency")
    income_growth: float = Field(0.08, description="6-month income growth percentage")
    repayment_history: Optional[float] = Field(0.90, ge=0.0, le=1.0, description="Past micro-credit repayment score")

class SHAPExplanationSchema(BaseModel):
    top_positive_factors: List[str]
    top_negative_factors: List[str]
    feature_contributions: Dict[str, float]
    causality_disclaimer: str

class ScoreResponseSchema(BaseModel):
    applicant_id: str
    repayment_probability: float
    creditbridge_score: int
    risk_category: str
    recommendation: str
    explanation: SHAPExplanationSchema
    disclaimer: str

class ApplicantSummarySchema(BaseModel):
    applicant_id: str
    age: int
    gender: str
    region: str
    income_bracket: str
    monthly_income: float
    target_repayment: Optional[int] = None

class PaginatedApplicantsSchema(BaseModel):
    total: int
    page: int
    limit: int
    applicants: List[Dict[str, Any]]

class ModelMetricsSchema(BaseModel):
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    confusion_matrix: Dict[str, int]

class ModelInfoSchema(BaseModel):
    model_name: str
    model_version: str
    algorithm: str
    feature_count: int
    features: List[str]
