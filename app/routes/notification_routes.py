from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from sqlalchemy.orm import Session
from ..database.connection import get_db
from ..notification_service import NotificationService, CostAnalysisService, RenewalReminderService
from ..schemas.notification import (
    NotificationResponse, NotificationUpdate, CostAnalysisRequest, 
    CostAnalysisResponse, SubscriptionRenewalReminder
)
from ..auth_utils import get_current_user_id
from ..schemas.auth import TokenData

router = APIRouter()


@router.get("/notifications", response_model=List[NotificationResponse])
def get_notifications(
    limit: int = Query(50, ge=1, le=100),
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """사용자의 알림 목록 조회"""
    notification_service = NotificationService(db)
    return notification_service.get_user_notifications(current_user, limit)


@router.get("/notifications/{notification_id}", response_model=NotificationResponse)
def get_notification(
    notification_id: int,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """특정 알림 조회"""
    notification_service = NotificationService(db)
    notifications = notification_service.get_user_notifications(current_user, limit=1000)
    
    notification = next((n for n in notifications if n.id == notification_id), None)
    if not notification:
        raise HTTPException(status_code=404, detail="알림을 찾을 수 없습니다.")
    
    return notification


@router.put("/notifications/{notification_id}", response_model=NotificationResponse)
def update_notification(
    notification_id: int,
    update_data: NotificationUpdate,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """알림 상태 업데이트"""
    notification_service = NotificationService(db)
    
    try:
        return notification_service.update_notification(notification_id, update_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/notifications/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_as_read(
    notification_id: int,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """알림을 읽음으로 표시"""
    notification_service = NotificationService(db)
    
    try:
        return notification_service.mark_as_read(notification_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/notifications/{notification_id}/dismiss", response_model=NotificationResponse)
def dismiss_notification(
    notification_id: int,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """알림을 무시로 표시"""
    notification_service = NotificationService(db)
    
    try:
        return notification_service.dismiss_notification(notification_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/cost-analysis", response_model=CostAnalysisResponse)
def perform_cost_analysis(
    request: CostAnalysisRequest,
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """비용 분석 수행"""
    cost_service = CostAnalysisService(db)
    
    try:
        return cost_service.analyze_costs(current_user, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"비용 분석 중 오류가 발생했습니다: {str(e)}")


@router.get("/cost-analysis/quick", response_model=CostAnalysisResponse)
def quick_cost_analysis(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """빠른 비용 분석 (기본 설정으로)"""
    cost_service = CostAnalysisService(db)
    
    # 기본 설정으로 분석 요청
    request = CostAnalysisRequest(include_predictions=False)
    
    try:
        return cost_service.analyze_costs(current_user, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"비용 분석 중 오류가 발생했습니다: {str(e)}")


@router.get("/renewal-reminders", response_model=List[SubscriptionRenewalReminder])
def get_renewal_reminders(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """갱신 알림이 필요한 구독 서비스 목록"""
    reminder_service = RenewalReminderService(db)
    return reminder_service.check_renewal_reminders(current_user)


@router.post("/renewal-reminders/generate")
def generate_renewal_notifications(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """구독 갱신 알림 생성"""
    reminder_service = RenewalReminderService(db)
    
    try:
        notifications = reminder_service.create_renewal_notifications(current_user)
        return {
            "message": f"{len(notifications)}개의 갱신 알림이 생성되었습니다.",
            "notifications_count": len(notifications)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"갱신 알림 생성 중 오류가 발생했습니다: {str(e)}")


@router.get("/notifications/unread/count")
def get_unread_notifications_count(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """읽지 않은 알림 개수"""
    notification_service = NotificationService(db)
    notifications = notification_service.get_user_notifications(current_user, limit=1000)
    
    unread_count = len([n for n in notifications if n.status == "pending"])
    
    return {
        "unread_count": unread_count,
        "total_count": len(notifications)
    }


@router.get("/notifications/summary")
def get_notifications_summary(
    current_user: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """알림 요약 정보"""
    notification_service = NotificationService(db)
    notifications = notification_service.get_user_notifications(current_user, limit=1000)
    
    # 상태별 개수
    status_counts = {}
    priority_counts = {}
    type_counts = {}
    
    for notification in notifications:
        # 상태별 개수
        status = notification.status
        status_counts[status] = status_counts.get(status, 0) + 1
        
        # 우선순위별 개수
        priority = notification.priority
        priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        # 유형별 개수
        notification_type = notification.type
        type_counts[notification_type] = type_counts.get(notification_type, 0) + 1
    
    return {
        "total_count": len(notifications),
        "status_counts": status_counts,
        "priority_counts": priority_counts,
        "type_counts": type_counts,
        "unread_count": status_counts.get("pending", 0)
    }
