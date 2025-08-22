from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date


class IngestRequest(BaseModel):
    user_id: str = Field(..., description="내부 유저 식별자")
    fintech_use_num: str = Field(..., description="핀테크이용번호 (24자리)")
    from_date: Optional[str] = Field(None, description="조회시작일자 (YYYYMMDD)")
    to_date: Optional[str] = Field(None, description="조회종료일자 (YYYYMMDD)")


class CardPayment(BaseModel):
    transaction_id: str
    occurred_at: datetime
    amount: int
    currency: str = "KRW"
    merchant_name: str
    card_company: Optional[str] = None
    account_number_masked: Optional[str] = None
    raw_category: Optional[str] = None


class SubscriptionItem(BaseModel):
    service_name: str
    monthly_fee: int
    next_billing_date: Optional[date] = None
    confidence: float = 0.0
    category: Optional[str] = None
    first_subscription_date: Optional[date] = None
    subscription_period_days: Optional[int] = None
    total_spent: Optional[int] = None
    last_transaction_date: Optional[datetime] = None
    source_transaction_ids: List[str] = Field(default_factory=list)


class IngestResponse(BaseModel):
    ingested_count: int
    detected_count: int
