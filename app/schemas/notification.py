from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum


class NotificationType(str, Enum):
    """알림 유형"""
    RENEWAL_REMINDER = "renewal_reminder"  # 갱신 알림
    HIGH_COST_ALERT = "high_cost_alert"    # 고비용 경고
    DUPLICATE_SERVICE = "duplicate_service" # 중복 서비스
    BUDGET_EXCEEDED = "budget_exceeded"     # 예산 초과
    SUBSCRIPTION_EXPIRED = "subscription_expired"  # 구독 만료


class NotificationPriority(str, Enum):
    """알림 우선순위"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class NotificationStatus(str, Enum):
    """알림 상태"""
    PENDING = "pending"
    READ = "read"
    DISMISSED = "dismissed"
    ACTIONED = "actioned"


class NotificationCreate(BaseModel):
    """알림 생성 요청"""
    user_id: str
    type: NotificationType
    title: str
    message: str
    priority: NotificationPriority = NotificationPriority.MEDIUM
    data: Optional[Dict[str, Any]] = None
    scheduled_at: Optional[datetime] = None


class NotificationResponse(BaseModel):
    """알림 응답"""
    id: int
    user_id: str
    type: NotificationType
    title: str
    message: str
    priority: NotificationPriority
    status: NotificationStatus
    data: Optional[Dict[str, Any]] = None
    created_at: datetime
    read_at: Optional[datetime] = None
    scheduled_at: Optional[datetime] = None


class NotificationUpdate(BaseModel):
    """알림 업데이트"""
    status: Optional[NotificationStatus] = None
    read_at: Optional[datetime] = None


class CostAnalysisRequest(BaseModel):
    """비용 분석 요청"""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    category_filter: Optional[List[str]] = None
    include_predictions: bool = True


class CostTrend(BaseModel):
    """비용 추이"""
    period: str  # "monthly", "quarterly", "yearly"
    date: date
    total_cost: int
    subscription_count: int
    change_percentage: Optional[float] = None


class CategoryCostBreakdown(BaseModel):
    """카테고리별 비용 분석"""
    category: str
    total_cost: int
    subscription_count: int
    average_cost: float
    percentage_of_total: float
    trend: str  # "increasing", "decreasing", "stable"


class CostAnalysisResponse(BaseModel):
    """비용 분석 응답"""
    period_summary: Dict[str, Any]
    cost_trends: List[CostTrend]
    category_breakdown: List[CategoryCostBreakdown]
    recommendations: List[str]
    generated_at: datetime


class BudgetAlert(BaseModel):
    """예산 경고"""
    user_id: str
    category: str
    current_spending: int
    budget_limit: int
    percentage_used: float
    days_remaining: int
    alert_level: str  # "warning", "critical"


class SubscriptionRenewalReminder(BaseModel):
    """구독 갱신 알림"""
    service_name: str
    next_billing_date: date
    monthly_fee: int
    days_until_renewal: int
    auto_renewal: bool
    reminder_sent: bool
    last_reminder_date: Optional[datetime] = None


class NotificationPreferences(BaseModel):
    """알림 설정"""
    user_id: str
    email_notifications: bool = True
    push_notifications: bool = True
    renewal_reminders: bool = True
    cost_alerts: bool = True
    duplicate_service_alerts: bool = True
    budget_alerts: bool = True
    reminder_days_before: int = 3  # 갱신 3일 전 알림
