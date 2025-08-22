from fastapi import APIRouter, Depends
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from ..database.connection import get_db
from ..notification_service import NotificationService, CostAnalysisService, RenewalReminderService
from ..database.store import DatabaseStore
from ..auth_utils import get_current_user_id
from datetime import date, timedelta

router = APIRouter()


@router.get("/dashboard/summary")
def get_dashboard_summary(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """대시보드 요약 정보 - 모든 핵심 데이터를 한 번에 제공"""
    
    # 각 서비스 인스턴스 생성
    db_store = DatabaseStore()
    notification_service = NotificationService(db)
    renewal_service = RenewalReminderService(db)
    
    # 구독 서비스 목록
    subscriptions = db_store.list_subscriptions(current_user)
    
    # 알림 정보
    notifications = notification_service.get_user_notifications(current_user, limit=100)
    unread_count = len([n for n in notifications if n.status == "pending"])
    
    # 갱신 예정 서비스
    renewal_reminders = renewal_service.check_renewal_reminders(current_user)
    
    # 비용 계산
    total_monthly_cost = sum(sub.monthly_fee for sub in subscriptions)
    total_subscriptions = len(subscriptions)
    
    # 카테고리별 통계
    category_stats = {}
    for sub in subscriptions:
        category = sub.category or "기타"
        if category not in category_stats:
            category_stats[category] = {"count": 0, "cost": 0}
        category_stats[category]["count"] += 1
        category_stats[category]["cost"] += sub.monthly_fee
    
    # 최근 거래 (지난 30일)
    recent_transactions = db_store.get_user_transactions(current_user, limit=100)
    print(recent_transactions)
    recent_spending = sum(t.amount for t in recent_transactions)
    
    return {
        "summary": {
            "total_subscriptions": total_subscriptions,
            "total_monthly_cost": total_monthly_cost,
            "unread_notifications": unread_count,
            "upcoming_renewals": len(renewal_reminders),
            "recent_spending": recent_spending,
            "average_cost_per_service": total_monthly_cost / total_subscriptions if total_subscriptions > 0 else 0
        },
        "subscriptions": [
            {
                "service_name": sub.service_name,
                "monthly_fee": sub.monthly_fee,
                "category": sub.category or "기타",
                "next_billing_date": sub.next_billing_date.isoformat() if sub.next_billing_date else None,
                "confidence": sub.confidence,
                "auto_renewal": sub.auto_renewal if hasattr(sub, 'auto_renewal') else True
            }
            for sub in subscriptions[:10]  # 최근 10개만
        ],
        "category_stats": [
            {
                "category": category,
                "count": stats["count"],
                "total_cost": stats["cost"],
                "percentage": (stats["cost"] / total_monthly_cost * 100) if total_monthly_cost > 0 else 0
            }
            for category, stats in sorted(category_stats.items(), key=lambda x: x[1]["cost"], reverse=True)
        ],
        "recent_notifications": [
            {
                "id": notif.id,
                "title": notif.title,
                "message": notif.message,
                "type": notif.type,
                "priority": notif.priority,
                "created_at": notif.created_at.isoformat(),
                "status": notif.status
            }
            for notif in notifications[:5]  # 최근 5개
        ],
        "renewal_reminders": [
            {
                "service_name": reminder.service_name,
                "next_billing_date": reminder.next_billing_date.isoformat(),
                "monthly_fee": reminder.monthly_fee,
                "days_until_renewal": reminder.days_until_renewal
            }
            for reminder in renewal_reminders[:5]  # 최근 5개
        ]
    }


@router.get("/dashboard/charts/cost-trends")
def get_cost_trends_chart(
    months: int = 6,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """비용 추이 차트 데이터"""
    
    cost_service = CostAnalysisService(db)
    
    # 지난 N개월 데이터
    end_date = date.today()
    start_date = end_date - timedelta(days=months * 30)
    
    from ..notification_schemas import CostAnalysisRequest
    request = CostAnalysisRequest(
        start_date=start_date,
        end_date=end_date,
        include_predictions=False
    )
    
    analysis = cost_service.analyze_costs(current_user, request)
    
    return {
        "labels": [trend.date.strftime("%Y-%m") for trend in analysis.cost_trends],
        "datasets": [
            {
                "label": "월별 구독 비용",
                "data": [trend.total_cost for trend in analysis.cost_trends],
                "borderColor": "#3B82F6",
                "backgroundColor": "rgba(59, 130, 246, 0.1)",
                "tension": 0.3
            }
        ],
        "total_cost": sum(trend.total_cost for trend in analysis.cost_trends),
        "trend_direction": "up" if len(analysis.cost_trends) >= 2 and analysis.cost_trends[-1].total_cost > analysis.cost_trends[0].total_cost else "down"
    }


@router.get("/dashboard/charts/category-breakdown")
def get_category_breakdown_chart(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """카테고리별 비용 분석 차트 데이터"""
    
    cost_service = CostAnalysisService(db)
    
    from ..notification_schemas import CostAnalysisRequest
    request = CostAnalysisRequest(include_predictions=False)
    
    analysis = cost_service.analyze_costs(current_user, request)
    
    colors = [
        "#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6",
        "#06B6D4", "#84CC16", "#F97316", "#EC4899", "#6B7280"
    ]
    
    return {
        "labels": [cat.category for cat in analysis.category_breakdown],
        "datasets": [
            {
                "data": [cat.total_cost for cat in analysis.category_breakdown],
                "backgroundColor": colors[:len(analysis.category_breakdown)],
                "borderWidth": 2,
                "borderColor": "#FFFFFF"
            }
        ],
        "category_details": [
            {
                "category": cat.category,
                "total_cost": cat.total_cost,
                "subscription_count": cat.subscription_count,
                "average_cost": cat.average_cost,
                "percentage": cat.percentage_of_total,
                "trend": cat.trend
            }
            for cat in analysis.category_breakdown
        ]
    }


@router.get("/dashboard/widgets/spending-insights")
def get_spending_insights(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """지출 인사이트 위젯"""
    
    db_store = DatabaseStore()
    subscriptions = db_store.list_subscriptions(current_user)
    
    if not subscriptions:
        return {
            "insights": ["아직 구독 서비스가 없습니다. 데이터를 수집해보세요."],
            "statistics": {}
        }
    
    total_cost = sum(sub.monthly_fee for sub in subscriptions)
    avg_cost = total_cost / len(subscriptions)
    
    # 고비용 서비스
    expensive_services = [sub for sub in subscriptions if sub.monthly_fee > avg_cost * 1.5]
    
    # 저비용 서비스
    cheap_services = [sub for sub in subscriptions if sub.monthly_fee < avg_cost * 0.5]
    
    insights = []
    
    if expensive_services:
        total_expensive = sum(sub.monthly_fee for sub in expensive_services)
        insights.append(f"고비용 서비스 {len(expensive_services)}개가 전체 비용의 {(total_expensive/total_cost*100):.1f}%를 차지합니다.")
    
    if len(subscriptions) >= 5:
        insights.append(f"현재 {len(subscriptions)}개의 구독 서비스를 이용 중입니다. 불필요한 서비스가 있는지 검토해보세요.")
    
    if total_cost > 100000:
        insights.append(f"월 구독 비용이 {total_cost:,}원입니다. 예산 관리를 권장합니다.")
    
    # 카테고리 다양성
    categories = set(sub.category or "기타" for sub in subscriptions)
    if len(categories) >= 4:
        insights.append(f"{len(categories)}개 카테고리의 다양한 서비스를 이용하고 있습니다.")
    
    if not insights:
        insights.append("구독 서비스가 적절하게 관리되고 있습니다.")
    
    return {
        "insights": insights,
        "statistics": {
            "total_services": len(subscriptions),
            "total_monthly_cost": total_cost,
            "average_cost": avg_cost,
            "most_expensive": max(subscriptions, key=lambda x: x.monthly_fee).service_name if subscriptions else None,
            "least_expensive": min(subscriptions, key=lambda x: x.monthly_fee).service_name if subscriptions else None,
            "category_count": len(categories)
        }
    }


@router.get("/dashboard/widgets/upcoming-bills")
def get_upcoming_bills(
    days: int = 30,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """다가오는 결제 일정"""
    
    db_store = DatabaseStore()
    subscriptions = db_store.list_subscriptions(current_user)
    
    today = date.today()
    upcoming_bills = []
    
    for sub in subscriptions:
        if sub.next_billing_date:
            days_until = (sub.next_billing_date - today).days
            if 0 <= days_until <= days:
                upcoming_bills.append({
                    "service_name": sub.service_name,
                    "amount": sub.monthly_fee,
                    "billing_date": sub.next_billing_date.isoformat(),
                    "days_until": days_until,
                    "category": sub.category or "기타",
                    "urgency": "urgent" if days_until <= 3 else "medium" if days_until <= 7 else "low"
                })
    
    # 날짜순 정렬
    upcoming_bills.sort(key=lambda x: x["days_until"])
    
    return upcoming_bills


@router.post("/dashboard/actions/generate-reminders")
def generate_dashboard_reminders(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """대시보드에서 갱신 알림 생성"""
    
    renewal_service = RenewalReminderService(db)
    
    try:
        notifications = renewal_service.create_renewal_notifications(current_user)
        return {
            "success": True,
            "message": f"{len(notifications)}개의 갱신 알림이 생성되었습니다.",
            "notifications_created": len(notifications)
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"알림 생성 중 오류가 발생했습니다: {str(e)}",
            "notifications_created": 0
        }
