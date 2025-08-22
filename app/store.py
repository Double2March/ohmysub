from typing import List
from .schemas.main import CardPayment, SubscriptionItem


class InMemoryStore:
    def __init__(self) -> None:
        self._payments: List[CardPayment] = []
        self._subscriptions: List[SubscriptionItem] = []

    def save_transactions(self, payments: List[CardPayment]) -> None:
        self._payments.extend(payments)

    def save_subscriptions(self, items: List[SubscriptionItem]) -> None:
        # 단순 병합 (동명이인 서비스는 덮어쓰기)
        existing = {s.service_name: s for s in self._subscriptions}
        for item in items:
            existing[item.service_name] = item
        self._subscriptions = list(existing.values())

    def list_subscriptions(self) -> List[SubscriptionItem]:
        return self._subscriptions
