from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from datetime import datetime, date, timedelta
from .database.connection import (
    NotificationDB, NotificationPreferencesDB, CostAnalysisDB, 
    BudgetDB, SubscriptionItemDB, CardPaymentDB
)
from .schemas.notification import (
    NotificationCreate, NotificationResponse, NotificationUpdate,
    CostAnalysisRequest, CostAnalysisResponse, CostTrend,
    CategoryCostBreakdown, BudgetAlert, SubscriptionRenewalReminder,
    NotificationPreferences
)


class NotificationService:
    """알림 서비스"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_notification(self, notification_data: NotificationCreate) -> NotificationResponse:
        """새 알림 생성"""
        db_notification = NotificationDB(
            user_id=notification_data.user_id,
            type=notification_data.type.value,
            title=notification_data.title,
            message=notification_data.message,
            priority=notification_data.priority.value,
            data=notification_data.data,
            scheduled_at=notification_data.scheduled_at
        )
        
        self.db.add(db_notification)
        self.db.commit()
        self.db.refresh(db_notification)
        
        return self._convert_to_response(db_notification)
    
    def get_user_notifications(self, user_id: str, limit: int = 50) -> List[NotificationResponse]:
        """사용자의 알림 목록 조회"""
        db_notifications = self.db.query(NotificationDB).filter(
            NotificationDB.user_id == user_id
        ).order_by(desc(NotificationDB.created_at)).limit(limit).all()
        
        return [self._convert_to_response(n) for n in db_notifications]
    
    def update_notification(self, notification_id: int, update_data: NotificationUpdate) -> NotificationResponse:
        """알림 업데이트"""
        notification = self.db.query(NotificationDB).filter(NotificationDB.id == notification_id).first()
        
        if not notification:
            raise ValueError("알림을 찾을 수 없습니다.")
        
        if update_data.status:
            notification.status = update_data.status.value
        
        if update_data.read_at:
            notification.read_at = update_data.read_at
        
        self.db.commit()
        self.db.refresh(notification)
        
        return self._convert_to_response(notification)
    
    def mark_as_read(self, notification_id: int) -> NotificationResponse:
        """알림을 읽음으로 표시"""
        return self.update_notification(
            notification_id, 
            NotificationUpdate(status="read", read_at=datetime.now())
        )
    
    def dismiss_notification(self, notification_id: int) -> NotificationResponse:
        """알림을 무시로 표시"""
        return self.update_notification(
            notification_id, 
            NotificationUpdate(status="dismissed")
        )
    
    def _convert_to_response(self, db_notification: NotificationDB) -> NotificationResponse:
        """데이터베이스 모델을 응답 모델로 변환"""
        return NotificationResponse(
            id=db_notification.id,
            user_id=db_notification.user_id,
            type=db_notification.type,
            title=db_notification.title,
            message=db_notification.message,
            priority=db_notification.priority,
            status=db_notification.status,
            data=db_notification.data,
            created_at=db_notification.created_at,
            read_at=db_notification.read_at,
            scheduled_at=db_notification.scheduled_at
        )


class CostAnalysisService:
    """비용 분석 서비스"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze_costs(self, user_id: str, request: CostAnalysisRequest) -> CostAnalysisResponse:
        """비용 분석 수행"""
        # 기본 기간 설정
        end_date = request.end_date or date.today()
        start_date = request.start_date or (end_date - timedelta(days=90))
        
        # 구독 서비스 조회
        subscriptions = self.db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.user_id == user_id,
                SubscriptionItemDB.is_active == True
            )
        ).all()
        
        # 거래 내역 조회
        transactions = self.db.query(CardPaymentDB).filter(
            and_(
                CardPaymentDB.user_id == user_id,
                CardPaymentDB.occurred_at >= start_date,
                CardPaymentDB.occurred_at <= end_date
            )
        ).all()
        
        # 비용 추이 분석
        cost_trends = self._analyze_cost_trends(subscriptions, start_date, end_date)
        
        # 카테고리별 분석
        category_breakdown = self._analyze_category_breakdown(subscriptions)
        
        # 권장사항 생성
        recommendations = self._generate_recommendations(subscriptions, transactions)
        
        # 기간 요약
        period_summary = {
            "start_date": start_date,
            "end_date": end_date,
            "total_subscriptions": len(subscriptions),
            "total_monthly_cost": sum(s.monthly_fee for s in subscriptions),
            "total_transactions": len(transactions),
            "total_spent": sum(t.amount for t in transactions)
        }
        
        return CostAnalysisResponse(
            period_summary=period_summary,
            cost_trends=cost_trends,
            category_breakdown=category_breakdown,
            recommendations=recommendations,
            generated_at=datetime.now()
        )
    
    def _analyze_cost_trends(self, subscriptions: List[SubscriptionItemDB], start_date: date, end_date: date) -> List[CostTrend]:
        """비용 추이 분석"""
        trends = []
        current_date = start_date
        
        while current_date <= end_date:
            # 해당 월의 구독 서비스들
            month_subscriptions = [
                s for s in subscriptions 
                if s.first_subscription_date and s.first_subscription_date <= current_date
            ]
            
            total_cost = sum(s.monthly_fee for s in month_subscriptions)
            
            # 이전 달과 비교
            change_percentage = None
            if len(trends) > 0:
                prev_cost = trends[-1].total_cost
                if prev_cost > 0:
                    change_percentage = ((total_cost - prev_cost) / prev_cost) * 100
            
            trend = CostTrend(
                period="monthly",
                date=current_date,
                total_cost=total_cost,
                subscription_count=len(month_subscriptions),
                change_percentage=change_percentage
            )
            trends.append(trend)
            
            # 다음 달로 (말일 오버플로우 방지)
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1, day=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1, day=1)
        
        return trends
    
    def _analyze_category_breakdown(self, subscriptions: List[SubscriptionItemDB]) -> List[CategoryCostBreakdown]:
        """카테고리별 비용 분석"""
        category_data = {}
        total_cost = sum(s.monthly_fee for s in subscriptions)
        
        for sub in subscriptions:
            category = sub.category or "other"
            if category not in category_data:
                category_data[category] = {
                    "total_cost": 0,
                    "subscription_count": 0,
                    "costs": []
                }
            
            category_data[category]["total_cost"] += sub.monthly_fee
            category_data[category]["subscription_count"] += 1
            category_data[category]["costs"].append(sub.monthly_fee)
        
        breakdown = []
        for category, data in category_data.items():
            avg_cost = data["total_cost"] / data["subscription_count"] if data["subscription_count"] > 0 else 0
            percentage = (data["total_cost"] / total_cost * 100) if total_cost > 0 else 0
            
            # 트렌드 판단 (간단한 구현)
            trend = "stable"
            if data["subscription_count"] > 1:
                costs = data["costs"]
                if len(costs) >= 2:
                    if costs[-1] > costs[0]:
                        trend = "increasing"
                    elif costs[-1] < costs[0]:
                        trend = "decreasing"
            
            breakdown.append(CategoryCostBreakdown(
                category=category,
                total_cost=data["total_cost"],
                subscription_count=data["subscription_count"],
                average_cost=avg_cost,
                percentage_of_total=percentage,
                trend=trend
            ))
        
        return sorted(breakdown, key=lambda x: x.total_cost, reverse=True)
    
    def _generate_recommendations(self, subscriptions: List[SubscriptionItemDB], transactions: List[CardPaymentDB]) -> List[str]:
        """권장사항 생성"""
        recommendations = []
        
        # 고비용 서비스 체크
        high_cost_services = [s for s in subscriptions if s.monthly_fee > 20000]
        if high_cost_services:
            total_high_cost = sum(s.monthly_fee for s in high_cost_services)
            recommendations.append(f"월 {total_high_cost:,}원의 고비용 서비스가 있습니다. 재검토를 권장합니다.")
        
        # 중복 서비스 체크
        service_names = [s.service_name.lower() for s in subscriptions]
        duplicates = []
        for i, name1 in enumerate(service_names):
            for j, name2 in enumerate(service_names[i+1:], i+1):
                if name1 in name2 or name2 in name1:
                    duplicates.append((subscriptions[i].service_name, subscriptions[j].service_name))
        
        if duplicates:
            recommendations.append(f"{len(duplicates)}개의 중복 서비스가 감지되었습니다. 통합을 고려해보세요.")
        
        # 카테고리별 비용 분산
        category_costs = {}
        for sub in subscriptions:
            category = sub.category or "other"
            category_costs[category] = category_costs.get(category, 0) + sub.monthly_fee
        
        if category_costs:
            max_category = max(category_costs.items(), key=lambda x: x[1])
            if max_category[1] > 50000:
                recommendations.append(f"{max_category[0]} 카테고리가 월 {max_category[1]:,}원으로 가장 높은 비용을 차지합니다.")
        
        if not recommendations:
            recommendations.append("구독 서비스가 적절하게 관리되고 있습니다.")
        
        return recommendations


class RenewalReminderService:
    """구독 갱신 알림 서비스"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_renewal_reminders(self, user_id: str) -> List[SubscriptionRenewalReminder]:
        """갱신 알림이 필요한 구독 서비스 확인"""
        today = date.today()
        reminders = []
        
        # 사용자의 알림 설정 확인
        prefs = self.db.query(NotificationPreferencesDB).filter(
            NotificationPreferencesDB.user_id == user_id
        ).first()
        
        if not prefs or not prefs.renewal_reminders:
            return reminders
        
        reminder_days = prefs.reminder_days_before
        
        # 갱신 예정인 구독 서비스들
        subscriptions = self.db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.user_id == user_id,
                SubscriptionItemDB.is_active == True,
                SubscriptionItemDB.next_billing_date.isnot(None)
            )
        ).all()
        
        for sub in subscriptions:
            if sub.next_billing_date:
                days_until = (sub.next_billing_date - today).days
                
                if 0 <= days_until <= reminder_days:
                    reminders.append(SubscriptionRenewalReminder(
                        service_name=sub.service_name,
                        next_billing_date=sub.next_billing_date,
                        monthly_fee=sub.monthly_fee,
                        days_until_renewal=days_until,
                        auto_renewal=sub.auto_renewal,
                        reminder_sent=False,
                        last_reminder_date=None
                    ))
        
        return reminders
    
    def create_renewal_notifications(self, user_id: str) -> List[NotificationResponse]:
        """갱신 알림 생성"""
        reminders = self.check_renewal_reminders(user_id)
        notifications = []
        
        for reminder in reminders:
            if reminder.days_until_renewal == 0:
                title = f"구독 갱신: {reminder.service_name}"
                message = f"오늘 {reminder.service_name} 구독이 갱신됩니다. 월 {reminder.monthly_fee:,}원이 청구됩니다."
                priority = "high"
            else:
                title = f"구독 갱신 예정: {reminder.service_name}"
                message = f"{reminder.days_until_renewal}일 후 {reminder.service_name} 구독이 갱신됩니다. 월 {reminder.monthly_fee:,}원이 청구됩니다."
                priority = "medium"
            
            notification_data = NotificationCreate(
                user_id=user_id,
                type="renewal_reminder",
                title=title,
                message=message,
                priority=priority,
                data={
                    "service_name": reminder.service_name,
                    "next_billing_date": reminder.next_billing_date.isoformat(),
                    "monthly_fee": reminder.monthly_fee,
                    "days_until_renewal": reminder.days_until_renewal
                }
            )
            
            notification_service = NotificationService(self.db)
            notification = notification_service.create_notification(notification_data)
            notifications.append(notification)
        
        return notifications
