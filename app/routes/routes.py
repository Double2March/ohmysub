from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from sqlalchemy.orm import Session
from ..schemas.main import IngestRequest, IngestResponse, SubscriptionItem
from ..api.external_client import ExternalCardAPIClient
from ..services.standardizer import Standardizer
from ..llm.analyzer import LlmSubscriptionAnalyzer
from ..store import InMemoryStore
from ..database.store import DatabaseStore
from ..database.connection import get_db
from ..auth_utils import get_current_user_id
from ..schemas.auth import TokenData

router = APIRouter()

# 기존 인메모리 저장소 (하위 호환성)
store = InMemoryStore()
# 새로운 데이터베이스 저장소
db_store = DatabaseStore()

external_client = ExternalCardAPIClient()
standardizer = Standardizer()
llm_analyzer = LlmSubscriptionAnalyzer()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/ingest", response_model=IngestResponse)
def ingest(req: IngestRequest, db: Session = Depends(get_db), current_user: TokenData = Depends(get_current_user_id)):
    try:
        # 1) 외부 카드사 API에서 거래내역 수집
        raw_transactions = external_client.fetch_card_transactions(
            api_url=req.fintech_use_num,  # API URL로 사용
            user_id=current_user
        )
        
        # 2) 표준화
        standardized = standardizer.to_card_payments(raw_transactions)
        
        # 3) LLM 구독 분석
        subscriptions = llm_analyzer.detect_subscriptions(standardized)
        
        # 4) 데이터베이스에 저장
        db_store.save_transactions(standardized, current_user)
        db_store.save_subscriptions(subscriptions, current_user)
        
        # 5) 기존 인메모리 저장소에도 저장 (하위 호환성)
        store.save_transactions(standardized)
        store.save_subscriptions(subscriptions)
        
        return IngestResponse(
            ingested_count=len(standardized),
            detected_count=len(subscriptions),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/subscriptions", response_model=List[SubscriptionItem])
def list_subscriptions(current_user: str = Depends(get_current_user_id)):
    """사용자의 구독 서비스 목록 조회"""
    return db_store.list_subscriptions(current_user)


@router.get("/subscriptions/summary")
def get_subscription_summary(current_user: str = Depends(get_current_user_id)):
    """구독 서비스 요약 정보"""
    return db_store.get_subscription_summary(current_user)


@router.get("/subscriptions/search", response_model=List[SubscriptionItem])
def search_subscriptions(query: str, current_user: str = Depends(get_current_user_id)):
    """서비스명으로 구독 서비스 검색"""
    if not query.strip():
        raise HTTPException(status_code=400, detail="검색어를 입력해주세요.")
    
    return db_store.search_subscriptions(query, current_user)


@router.get("/subscriptions/{service_name}/transactions")
def get_service_transactions(service_name: str, current_user: str = Depends(get_current_user_id)):
    """특정 구독 서비스의 거래 내역 조회"""
    transactions = db_store.get_transactions_by_service(service_name, current_user)
    if not transactions:
        raise HTTPException(status_code=404, detail=f"서비스 '{service_name}'를 찾을 수 없습니다.")
    
    return [
        {
            "transaction_id": t.transaction_id,
            "occurred_at": t.occurred_at,
            "amount": t.amount,
            "merchant_name": t.merchant_name,
            "card_company": t.card_company
        }
        for t in transactions
    ]


@router.delete("/subscriptions/{service_name}")
def delete_subscription(service_name: str, current_user: str = Depends(get_current_user_id)):
    """구독 서비스 삭제"""
    success = db_store.delete_subscription(service_name, current_user)
    if not success:
        raise HTTPException(status_code=404, detail=f"서비스 '{service_name}'를 찾을 수 없습니다.")
    
    return {"message": f"서비스 '{service_name}'가 삭제되었습니다."}


@router.get("/transactions")
def get_user_transactions(current_user: str = Depends(get_current_user_id), limit: int = 100):
    """사용자의 거래 내역 조회"""
    return db_store.get_user_transactions(current_user, limit)


@router.get("/analyze/patterns")
def analyze_patterns(current_user: str = Depends(get_current_user_id)):
    """구독 패턴 분석 (LLM 기반)"""
    try:
        payments = db_store.get_user_transactions(current_user, limit=1000)
        if not payments:
            raise HTTPException(status_code=400, detail="분석할 거래 데이터가 없습니다. 먼저 /ingest를 호출해주세요.")
        
        patterns = llm_analyzer.analyze_subscription_patterns(payments)
        return {
            "status": "success",
            "analysis": patterns,
            "transaction_count": len(payments)
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/llm/status")
def get_llm_status():
    """LLM 연결 상태 확인"""
    return {
        "llm_available": llm_analyzer.client is not None,
        "model_name": llm_analyzer.model_name,
        "mode": "LLM" if llm_analyzer.client else "Stub"
    }


@router.get("/database/status")
def get_database_status():
    """데이터베이스 상태 확인"""
    try:
        # 간단한 데이터베이스 연결 테스트
        db = next(get_db())
        db.execute("SELECT 1")
        db.close()
        return {"status": "connected", "database": "SQLite"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


@router.post("/migrate")
def migrate_data(current_user: str = Depends(get_current_user_id)):
    """기존 인메모리 데이터를 데이터베이스로 마이그레이션"""
    try:
        # 기존 인메모리 데이터 가져오기
        old_subscriptions = store.list_subscriptions()
        old_payments = store._payments
        
        if not old_subscriptions and not old_payments:
            return {"message": "마이그레이션할 데이터가 없습니다."}
        
        # 데이터베이스에 저장
        if old_payments:
            db_store.save_transactions(old_payments, current_user)
        
        if old_subscriptions:
            db_store.save_subscriptions(old_subscriptions, current_user)
        
        return {
            "message": "데이터 마이그레이션이 완료되었습니다.",
            "migrated_payments": len(old_payments),
            "migrated_subscriptions": len(old_subscriptions)
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
