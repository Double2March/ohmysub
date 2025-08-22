from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Date, Text, ForeignKey, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
import os

# 데이터베이스 URL 설정
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ohmysub.db")

# 엔진 생성
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

# 세션 팩토리 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 베이스 클래스
Base = declarative_base()


class UserDB(Base):
    """사용자 정보 데이터베이스 모델"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # 관계 설정
    card_payments = relationship("CardPaymentDB", back_populates="user")
    subscriptions = relationship("SubscriptionItemDB", back_populates="user")
    notifications = relationship("NotificationDB", back_populates="user")
    notification_preferences = relationship("NotificationPreferencesDB", back_populates="user", uselist=False)


class CardPaymentDB(Base):
    """카드 결제 거래 데이터베이스 모델"""
    __tablename__ = "card_payments"
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True, nullable=False)
    occurred_at = Column(DateTime, nullable=False)
    amount = Column(Integer, nullable=False)
    currency = Column(String, default="KRW")
    merchant_name = Column(String, nullable=False)
    card_company = Column(String)
    account_number_masked = Column(String)
    raw_category = Column(String)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # 관계 설정
    user = relationship("UserDB", back_populates="card_payments")


class SubscriptionItemDB(Base):
    """구독 서비스 데이터베이스 모델"""
    __tablename__ = "subscription_items"
    
    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String, index=True, nullable=False)
    monthly_fee = Column(Integer, nullable=False)
    next_billing_date = Column(Date)
    confidence = Column(Float, default=0.0)
    category = Column(String)
    first_subscription_date = Column(Date)
    subscription_period_days = Column(Integer)
    total_spent = Column(Integer)
    last_transaction_date = Column(DateTime)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    auto_renewal = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # 관계 설정
    user = relationship("UserDB", back_populates="subscriptions")
    transactions = relationship("SubscriptionTransactionDB", back_populates="subscription")


class SubscriptionTransactionDB(Base):
    """구독 서비스와 거래 내역의 연결 테이블"""
    __tablename__ = "subscription_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    subscription_id = Column(Integer, ForeignKey("subscription_items.id"), nullable=False)
    transaction_id = Column(String, ForeignKey("card_payments.transaction_id"), nullable=False)
    created_at = Column(DateTime, default=func.now())
    
    # 관계 설정
    subscription = relationship("SubscriptionItemDB", back_populates="transactions")


class NotificationDB(Base):
    """알림 데이터베이스 모델"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    type = Column(String, nullable=False)  # NotificationType
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    priority = Column(String, default="medium")  # NotificationPriority
    status = Column(String, default="pending")  # NotificationStatus
    data = Column(JSON)  # 추가 데이터
    created_at = Column(DateTime, default=func.now())
    read_at = Column(DateTime)
    scheduled_at = Column(DateTime)
    
    # 관계 설정
    user = relationship("UserDB", back_populates="notifications")


class NotificationPreferencesDB(Base):
    """알림 설정 데이터베이스 모델"""
    __tablename__ = "notification_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, index=True, nullable=False)
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=True)
    renewal_reminders = Column(Boolean, default=True)
    cost_alerts = Column(Boolean, default=True)
    duplicate_service_alerts = Column(Boolean, default=True)
    budget_alerts = Column(Boolean, default=True)
    reminder_days_before = Column(Integer, default=3)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # 관계 설정
    user = relationship("UserDB", back_populates="notification_preferences")


class CostAnalysisDB(Base):
    """비용 분석 데이터베이스 모델"""
    __tablename__ = "cost_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    analysis_date = Column(Date, nullable=False)
    period_type = Column(String, nullable=False)  # "monthly", "quarterly", "yearly"
    total_cost = Column(Integer, nullable=False)
    subscription_count = Column(Integer, nullable=False)
    category_breakdown = Column(JSON)  # 카테고리별 비용
    recommendations = Column(JSON)  # 권장사항
    created_at = Column(DateTime, default=func.now())


class BudgetDB(Base):
    """예산 설정 데이터베이스 모델"""
    __tablename__ = "budgets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    category = Column(String, nullable=False)
    monthly_limit = Column(Integer, nullable=False)
    yearly_limit = Column(Integer)
    alert_threshold = Column(Float, default=0.8)  # 80% 도달 시 경고
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


# 데이터베이스 테이블 생성
def create_tables():
    Base.metadata.create_all(bind=engine)


# 데이터베이스 세션 의존성
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 초기 데이터베이스 설정
create_tables()
