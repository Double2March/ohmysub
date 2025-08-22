from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime, date
from .connection import get_db, CardPaymentDB, SubscriptionItemDB, SubscriptionTransactionDB, UserDB
from ..schemas.main import CardPayment, SubscriptionItem


class DatabaseStore:
    """SQLAlchemy 기반 영구 저장소"""
    
    def __init__(self):
        self.db: Optional[Session] = None
    
    def _get_db(self) -> Session:
        """데이터베이스 세션 가져오기"""
        if not self.db:
            self.db = next(get_db())
        return self.db
    
    def save_bank_api_transactions(self, api_response: Dict[str, Any], user_id: str) -> int:
        """
        은행 API 응답 데이터를 파싱하여 데이터베이스에 저장
        
        Args:
            api_response: 은행 API 응답 데이터
            user_id: 사용자 ID
            
        Returns:
            저장된 거래내역 수
        """
        db = self._get_db()
        saved_count = 0
        
        if "res_list" not in api_response:
            return 0
        
        for transaction_data in api_response["res_list"]:
            try:
                # 거래 ID 생성 (은행 API에는 고유 ID가 없으므로 조합으로 생성)
                transaction_id = f"{api_response.get('bank_name', 'UNKNOWN')}_{transaction_data['tran_date']}_{transaction_data['tran_time']}_{transaction_data['tran_amt']}"
                
                # 중복 체크
                existing = db.query(CardPaymentDB).filter(
                    CardPaymentDB.transaction_id == transaction_id
                ).first()
                
                if existing:
                    continue
                
                # 거래일시 파싱
                tran_date = transaction_data['tran_date']
                tran_time = transaction_data['tran_time']
                occurred_at = datetime.strptime(f"{tran_date} {tran_time}", "%Y%m%d %H%M%S")
                
                # 금액 파싱
                amount = int(transaction_data['tran_amt'])
                
                # 카드사 정보 추출
                card_company = transaction_data.get('branch_name', '').replace('카드', '')
                
                # DB 모델 생성
                db_transaction = CardPaymentDB(
                    transaction_id=transaction_id,
                    occurred_at=occurred_at,
                    amount=amount,
                    currency="KRW",
                    merchant_name=transaction_data['printed_content'],
                    card_company=card_company,
                    account_number_masked=api_response.get('fintech_use_num', ''),
                    raw_category=None,  # LLM이 분석할 예정
                    user_id=user_id
                )
                
                db.add(db_transaction)
                saved_count += 1
                
            except Exception as e:
                print(f"거래내역 저장 중 오류: {e}")
                continue
        
        try:
            db.commit()
            print(f"총 {saved_count}건의 거래내역이 저장되었습니다.")
        except Exception as e:
            db.rollback()
            print(f"데이터베이스 저장 중 오류: {e}")
            return 0
        
        return saved_count
    
    def save_transactions(self, payments: List[CardPayment], user_id: str) -> None:
        """거래 내역을 데이터베이스에 저장"""
        db = self._get_db()
        
        for payment in payments:
            # 중복 체크
            existing = db.query(CardPaymentDB).filter(
                CardPaymentDB.transaction_id == payment.transaction_id
            ).first()
            
            if not existing:
                db_payment = CardPaymentDB(
                    transaction_id=payment.transaction_id,
                    occurred_at=payment.occurred_at,
                    amount=payment.amount,
                    currency=payment.currency,
                    merchant_name=payment.merchant_name,
                    card_company=payment.card_company,
                    account_number_masked=payment.account_number_masked,
                    raw_category=payment.raw_category,
                    user_id=user_id
                )
                db.add(db_payment)
        
        db.commit()
    
    def save_subscriptions(self, items: List[SubscriptionItem], user_id: str) -> None:
        """구독 서비스를 데이터베이스에 저장"""
        db = self._get_db()
        
        for item in items:
            # 기존 구독 서비스 확인
            existing = db.query(SubscriptionItemDB).filter(
                and_(
                    SubscriptionItemDB.service_name == item.service_name,
                    SubscriptionItemDB.user_id == user_id
                )
            ).first()
            
            if existing:
                # 기존 항목 업데이트
                existing.monthly_fee = item.monthly_fee
                existing.next_billing_date = item.next_billing_date
                existing.confidence = item.confidence
                existing.category = item.category
                existing.first_subscription_date = item.first_subscription_date
                existing.subscription_period_days = item.subscription_period_days
                existing.total_spent = item.total_spent
                existing.last_transaction_date = item.last_transaction_date
                existing.updated_at = datetime.now()
            else:
                # 새 항목 생성
                db_item = SubscriptionItemDB(
                    service_name=item.service_name,
                    monthly_fee=item.monthly_fee,
                    next_billing_date=item.next_billing_date,
                    confidence=item.confidence,
                    category=item.category,
                    first_subscription_date=item.first_subscription_date,
                    subscription_period_days=item.subscription_period_days,
                    total_spent=item.total_spent,
                    last_transaction_date=item.last_transaction_date,
                    user_id=user_id
                )
                db.add(db_item)
                db.flush()  # ID 생성을 위해 flush
                
                # 거래 내역 연결
                for transaction_id in item.source_transaction_ids:
                    db_transaction = SubscriptionTransactionDB(
                        subscription_id=db_item.id,
                        transaction_id=transaction_id
                    )
                    db.add(db_transaction)
        
        db.commit()
    
    def list_subscriptions(self, user_id: str) -> List[SubscriptionItem]:
        """사용자의 구독 서비스 목록 조회"""
        db = self._get_db()
        
        db_items = db.query(SubscriptionItemDB).filter(
            SubscriptionItemDB.user_id == user_id
        ).all()
        
        subscriptions = []
        for db_item in db_items:
            # 연결된 거래 내역 ID 가져오기
            transaction_ids = [
                st.transaction_id for st in db_item.transactions
            ]
            
            subscription = SubscriptionItem(
                service_name=db_item.service_name,
                monthly_fee=db_item.monthly_fee,
                next_billing_date=db_item.next_billing_date,
                confidence=db_item.confidence,
                category=db_item.category,
                source_transaction_ids=transaction_ids,
                first_subscription_date=db_item.first_subscription_date,
                subscription_period_days=db_item.subscription_period_days,
                total_spent=db_item.total_spent,
                last_transaction_date=db_item.last_transaction_date
            )
            subscriptions.append(subscription)
        
        return subscriptions
    
    def get_transactions_by_service(self, service_name: str, user_id: str) -> List[CardPayment]:
        """특정 구독 서비스의 거래 내역 조회"""
        db = self._get_db()
        
        # 구독 서비스 찾기
        subscription = db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.service_name == service_name,
                SubscriptionItemDB.user_id == user_id
            )
        ).first()
        
        if not subscription:
            return []
        
        # 연결된 거래 내역 조회
        transaction_ids = [st.transaction_id for st in subscription.transactions]
        db_transactions = db.query(CardPaymentDB).filter(
            CardPaymentDB.transaction_id.in_(transaction_ids)
        ).all()
        
        transactions = []
        for db_tx in db_transactions:
            transaction = CardPayment(
                transaction_id=db_tx.transaction_id,
                occurred_at=db_tx.occurred_at,
                amount=db_tx.amount,
                currency=db_tx.currency,
                merchant_name=db_tx.merchant_name,
                card_company=db_tx.card_company,
                account_number_masked=db_tx.account_number_masked,
                raw_category=db_tx.raw_category
            )
            transactions.append(transaction)
        
        return transactions
    
    def search_subscriptions(self, query: str, user_id: str) -> List[SubscriptionItem]:
        """서비스명으로 구독 서비스 검색"""
        db = self._get_db()
        
        db_items = db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.service_name.contains(query),
                SubscriptionItemDB.user_id == user_id
            )
        ).all()
        
        subscriptions = []
        for db_item in db_items:
            transaction_ids = [
                st.transaction_id for st in db_item.transactions
            ]
            
            subscription = SubscriptionItem(
                service_name=db_item.service_name,
                monthly_fee=db_item.monthly_fee,
                next_billing_date=db_item.next_billing_date,
                confidence=db_item.confidence,
                category=db_item.category,
                source_transaction_ids=transaction_ids,
                first_subscription_date=db_item.first_subscription_date,
                subscription_period_days=db_item.subscription_period_days,
                total_spent=db_item.total_spent,
                last_transaction_date=db_item.last_transaction_date
            )
            subscriptions.append(subscription)
        
        return subscriptions
    
    def get_subscription_summary(self, user_id: str) -> Dict[str, Any]:
        """구독 서비스 요약 정보"""
        db = self._get_db()
        
        # 총 구독 수
        total_count = db.query(SubscriptionItemDB).filter(
            SubscriptionItemDB.user_id == user_id
        ).count()
        
        # 총 월 비용
        total_cost = db.query(func.sum(SubscriptionItemDB.monthly_fee)).filter(
            SubscriptionItemDB.user_id == user_id
        ).scalar() or 0
        
        # 카테고리별 비용
        category_costs = db.query(
            SubscriptionItemDB.category,
            func.sum(SubscriptionItemDB.monthly_fee)
        ).filter(
            SubscriptionItemDB.user_id == user_id
        ).group_by(SubscriptionItemDB.category).all()
        
        category_breakdown = {cat: cost for cat, cost in category_costs}
        
        # 신뢰도 분포
        high_confidence = db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.user_id == user_id,
                SubscriptionItemDB.confidence >= 0.8
            )
        ).count()
        
        low_confidence = db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.user_id == user_id,
                SubscriptionItemDB.confidence < 0.5
            )
        ).count()
        
        return {
            "total_subscriptions": total_count,
            "total_monthly_cost": total_cost,
            "category_breakdown": category_breakdown,
            "high_confidence_count": high_confidence,
            "low_confidence_count": low_confidence
        }
    
    def delete_subscription(self, service_name: str, user_id: str) -> bool:
        """구독 서비스 삭제"""
        db = self._get_db()
        
        subscription = db.query(SubscriptionItemDB).filter(
            and_(
                SubscriptionItemDB.service_name == service_name,
                SubscriptionItemDB.user_id == user_id
            )
        ).first()
        
        if not subscription:
            return False
        
        # 연결된 거래 내역 먼저 삭제
        db.query(SubscriptionTransactionDB).filter(
            SubscriptionTransactionDB.subscription_id == subscription.id
        ).delete()
        
        # 구독 서비스 삭제
        db.delete(subscription)
        db.commit()
        
        return True
    
    def get_user_transactions(self, user_id: str, limit: int = 100) -> List[CardPayment]:
        """사용자의 거래 내역 조회"""
        db = self._get_db()
        
        db_transactions = db.query(CardPaymentDB).filter(
            CardPaymentDB.user_id == user_id
        ).order_by(CardPaymentDB.occurred_at.desc()).limit(limit).all()
        
        transactions = []
        for db_tx in db_transactions:
            transaction = CardPayment(
                transaction_id=db_tx.transaction_id,
                occurred_at=db_tx.occurred_at,
                amount=db_tx.amount,
                currency=db_tx.currency,
                merchant_name=db_tx.merchant_name,
                card_company=db_tx.card_company,
                account_number_masked=db_tx.account_number_masked,
                raw_category=db_tx.raw_category
            )
            transactions.append(transaction)
        
        return transactions
    
    def close(self):
        """데이터베이스 연결 종료"""
        if self.db:
            self.db.close()
            self.db = None
