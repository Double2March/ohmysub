from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from sqlalchemy.orm import Session
from ..schemas.main import IngestRequest, IngestResponse, SubscriptionItem
from ..api.external_client import ExternalCardAPIClient
from ..services.standardizer import Standardizer
from ..llm.analyzer import LlmSubscriptionAnalyzer
from ..database.store import DatabaseStore
from ..database.connection import get_db
from ..auth_utils import get_current_user_id

router = APIRouter()

external_client = ExternalCardAPIClient()
standardizer = Standardizer()
llm_analyzer = LlmSubscriptionAnalyzer()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/ingest", response_model=IngestResponse)
def ingest(req: IngestRequest, db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    try:
        # 1) 외부 카드사 API에서 거래내역 수집 (은행 API 응답 형태)
        bank_response = external_client.fetch_card_transactions(
            api_url=req.fintech_use_num,
            user_id=current_user
        )

        # 2) 은행 API 응답 → 표준 포맷 변환
        raw_transactions = []
        for tx in bank_response.get("res_list", []):
            tran_date = tx["tran_date"]
            tran_time = tx["tran_time"]
            raw_transactions.append({
                "transaction_id": f"{bank_response.get('bank_name', 'UNKNOWN')}_{tran_date}_{tran_time}_{tx['tran_amt']}",
                "occurred_at": f"{tran_date[:4]}-{tran_date[4:6]}-{tran_date[6:8]}T{tran_time[:2]}:{tran_time[2:4]}:{tran_time[4:6]}",
                "amount": tx["tran_amt"],
                "currency": "KRW",
                "merchant_name": tx["printed_content"],
                "card_company": tx.get("branch_name", "").replace("카드", ""),
                "account_number_masked": bank_response.get("fintech_use_num", ""),
                "category": None,
            })
        standardized = standardizer.to_card_payments(raw_transactions)

        # 3) LLM 구독 분석
        subscriptions = llm_analyzer.detect_subscriptions(standardized)

        # 4) 데이터베이스에 저장
        db_store = DatabaseStore(db)
        db_store.save_transactions(standardized, current_user)
        db_store.save_subscriptions(subscriptions, current_user)

        return IngestResponse(
            ingested_count=len(standardized),
            detected_count=len(subscriptions),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/subscriptions", response_model=List[SubscriptionItem])
def list_subscriptions(db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    """사용자의 구독 서비스 목록 조회"""
    return DatabaseStore(db).list_subscriptions(current_user)


@router.get("/subscriptions/summary")
def get_subscription_summary(db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    """구독 서비스 요약 정보"""
    return DatabaseStore(db).get_subscription_summary(current_user)


@router.get("/subscriptions/search", response_model=List[SubscriptionItem])
def search_subscriptions(query: str, db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    """서비스명으로 구독 서비스 검색"""
    if not query.strip():
        raise HTTPException(status_code=400, detail="검색어를 입력해주세요.")

    return DatabaseStore(db).search_subscriptions(query, current_user)


@router.get("/subscriptions/{service_name}/transactions")
def get_service_transactions(service_name: str, db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    """특정 구독 서비스의 거래 내역 조회"""
    transactions = DatabaseStore(db).get_transactions_by_service(service_name, current_user)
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
def delete_subscription(service_name: str, db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    """구독 서비스 삭제"""
    success = DatabaseStore(db).delete_subscription(service_name, current_user)
    if not success:
        raise HTTPException(status_code=404, detail=f"서비스 '{service_name}'를 찾을 수 없습니다.")

    return {"message": f"서비스 '{service_name}'가 삭제되었습니다."}


@router.get("/transactions")
def get_user_transactions(db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id), limit: int = 100):
    """사용자의 거래 내역 조회"""
    return DatabaseStore(db).get_user_transactions(current_user, limit)


@router.get("/analyze/patterns")
def analyze_patterns(db: Session = Depends(get_db), current_user: str = Depends(get_current_user_id)):
    """구독 패턴 분석 (LLM 기반)"""
    try:
        payments = DatabaseStore(db).get_user_transactions(current_user, limit=1000)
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
def get_database_status(db: Session = Depends(get_db)):
    """데이터베이스 상태 확인"""
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        return {"status": "connected", "database": "SQLite"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
