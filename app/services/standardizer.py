from datetime import datetime
from typing import List, Dict
from ..schemas.main import CardPayment


class Standardizer:
    def to_card_payments(self, raw_transactions: List[Dict]) -> List[CardPayment]:
        standardized: List[CardPayment] = []
        for tx in raw_transactions:
            standardized.append(
                CardPayment(
                    transaction_id=tx["transaction_id"],
                    occurred_at=datetime.fromisoformat(tx["occurred_at"]),
                    amount=int(tx["amount"]),
                    currency=tx.get("currency", "KRW"),
                    merchant_name=tx.get("merchant") or tx.get("merchant_name", ""),
                    card_company=tx.get("card_company"),
                    account_number_masked=tx.get("account_number_masked"),
                    raw_category=tx.get("category"),
                )
            )
        standardized.sort(key=lambda x: x.occurred_at)
        return standardized
