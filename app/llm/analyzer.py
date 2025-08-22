from typing import List, Dict, Any
from datetime import date, datetime, timedelta
import json
import os
import re
from collections import defaultdict
from openai import OpenAI
from ..schemas.main import CardPayment, SubscriptionItem


class LlmSubscriptionAnalyzer:
    def __init__(self):
        # Ollama 또는 OpenAI 클라이언트 초기화
        self.client = None
        self.model_name = "gpt-3.5-turbo"  # 기본값
        
        # 환경 변수에서 설정 확인
        if os.getenv("OLLAMA_BASE_URL"):
            # Ollama 사용
            self.client = OpenAI(
                base_url=os.getenv("OLLAMA_BASE_URL"),
                api_key="ollama"  # Ollama는 API 키가 필요 없음
            )
            self.model_name = os.getenv("OLLAMA_MODEL", "llama2")
        elif os.getenv("OPENAI_API_KEY"):
            # OpenAI 사용
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model_name = "gpt-3.5-turbo"
        else:
            # 스텁 모드 (개발용)
            self.client = None

    def detect_subscriptions(self, payments: List[CardPayment]) -> List[SubscriptionItem]:
        if not self.client:
            # 스텁 모드: 개선된 로직 사용
            return self._detect_subscriptions_stub(payments)
        
        # LLM 모드: 실제 AI 분석 수행
        return self._detect_subscriptions_llm(payments)

    def _detect_subscriptions_stub(self, payments: List[CardPayment]) -> List[SubscriptionItem]:
        """개선된 스텁 로직 - 구독 서비스 패턴 분석"""
        subscriptions: Dict[str, SubscriptionItem] = {}
        
        # 구독 서비스 키워드 및 패턴 정의
        subscription_patterns = {
            # OTT/비디오 서비스
            "netflix": {"category": "entertainment", "base_fee": 13500, "confidence": 0.9},
            "disney": {"category": "entertainment", "base_fee": 9900, "confidence": 0.9},
            "tving": {"category": "entertainment", "base_fee": 13900, "confidence": 0.9},
            "wavve": {"category": "entertainment", "base_fee": 13900, "confidence": 0.9},
            "youtube": {"category": "entertainment", "base_fee": 10461, "confidence": 0.8},
            
            # 음악 서비스
            "spotify": {"category": "music", "base_fee": 11000, "confidence": 0.9},
            "apple music": {"category": "music", "base_fee": 5500, "confidence": 0.9},
            "melon": {"category": "music", "base_fee": 8900, "confidence": 0.9},
            "genie": {"category": "music", "base_fee": 8900, "confidence": 0.9},
            
            # 소프트웨어/도구
            "chatgpt": {"category": "software", "base_fee": 22000, "confidence": 0.9},
            "notion": {"category": "software", "base_fee": 8000, "confidence": 0.9},
            "figma": {"category": "software", "base_fee": 12000, "confidence": 0.9},
            "adobe": {"category": "software", "base_fee": 22000, "confidence": 0.9},
            "microsoft": {"category": "software", "base_fee": 11675, "confidence": 0.9},
            "google workspace": {"category": "software", "base_fee": 4900, "confidence": 0.9},
            "dropbox": {"category": "software", "base_fee": 12000, "confidence": 0.9},
            "slack": {"category": "software", "base_fee": 8000, "confidence": 0.9},
            "zoom": {"category": "software", "base_fee": 14809, "confidence": 0.9},
            
            # 게임 서비스
            "playstation": {"category": "gaming", "base_fee": 4365, "confidence": 0.9},
            "xbox": {"category": "gaming", "base_fee": 13900, "confidence": 0.9},
            "nintendo": {"category": "gaming", "base_fee": 2239, "confidence": 0.9},
            "steam": {"category": "gaming", "base_fee": 5000, "confidence": 0.8},
            "discord": {"category": "gaming", "base_fee": 11000, "confidence": 0.8},
            "twitch": {"category": "gaming", "base_fee": 11000, "confidence": 0.8},
            
            # 교육 서비스
            "coursera": {"category": "education", "base_fee": 49157, "confidence": 0.9},
            "udemy": {"category": "education", "base_fee": 12000, "confidence": 0.8},
            "skillshare": {"category": "education", "base_fee": 14997, "confidence": 0.8},
            "duolingo": {"category": "education", "base_fee": 11818, "confidence": 0.8},
            "babbel": {"category": "education", "base_fee": 15201, "confidence": 0.8},
            
            # 건강/피트니스
            "headspace": {"category": "health", "base_fee": 11904, "confidence": 0.9},
            "calm": {"category": "health", "base_fee": 12000, "confidence": 0.9},
            "myfitnesspal": {"category": "health", "base_fee": 8000, "confidence": 0.8},
            "strava": {"category": "health", "base_fee": 8000, "confidence": 0.8},
            "fitbit": {"category": "health", "base_fee": 12000, "confidence": 0.8},
            "noom": {"category": "health", "base_fee": 45000, "confidence": 0.9},
        }
        
        # 거래 패턴 분석을 위한 그룹화
        merchant_groups = defaultdict(list)
        for payment in payments:
            merchant_groups[payment.merchant_name.lower()].append(payment)
        
        # 각 상점별로 구독 패턴 분석
        for merchant_name, transactions in merchant_groups.items():
            # 키워드 매칭
            matched_pattern = None
            for keyword, pattern in subscription_patterns.items():
                if keyword in merchant_name:
                    matched_pattern = pattern
                    break
            
            if not matched_pattern:
                # 패턴 매칭이 안 되면 거래 패턴으로 분석
                if self._is_subscription_by_pattern(transactions):
                    matched_pattern = {
                        "category": "other",
                        "base_fee": self._estimate_monthly_fee(transactions),
                        "confidence": 0.6  # 패턴 기반이므로 낮은 신뢰도
                    }
            
            if matched_pattern:
                # 구독 서비스로 판단
                service_name = self._normalize_service_name(merchant_name)
                
                # 기존 구독 서비스인지 확인
                if service_name in subscriptions:
                    # 기존 구독 서비스 업데이트
                    existing = subscriptions[service_name]
                    existing.source_transaction_ids.extend([t.transaction_id for t in transactions])
                    existing.confidence = min(0.95, existing.confidence + 0.1)
                    existing.monthly_fee = self._estimate_monthly_fee(transactions)
                else:
                    # 새로운 구독 서비스 생성
                    subscription = SubscriptionItem(
                        service_name=service_name,
                        monthly_fee=matched_pattern["base_fee"],
                        next_billing_date=self._estimate_next_billing_date(transactions),
                        confidence=matched_pattern["confidence"],
                        category=matched_pattern["category"],
                        source_transaction_ids=[t.transaction_id for t in transactions],
                        first_subscription_date=self._get_first_transaction_date(transactions),
                        subscription_period_days=self._estimate_subscription_period(transactions),
                        total_spent=sum(t.amount for t in transactions),
                        last_transaction_date=max(t.occurred_at for t in transactions)
                    )
                    subscriptions[service_name] = subscription
            
        return list(subscriptions.values())

    def _is_subscription_by_pattern(self, transactions: List[CardPayment]) -> bool:
        """거래 패턴으로 구독 서비스 여부 판단"""
        if len(transactions) < 2:
            return False
        
        # 거래 금액이 비슷한지 확인
        amounts = [t.amount for t in transactions]
        avg_amount = sum(amounts) / len(amounts)
        variance = sum((a - avg_amount) ** 2 for a in amounts) / len(amounts)
        
        # 금액 변동이 20% 이내인지 확인
        if variance / (avg_amount ** 2) > 0.04:  # 20% 변동
            return False
        
        # 거래 간격이 일정한지 확인 (월간 구독 가정)
        sorted_transactions = sorted(transactions, key=lambda x: x.occurred_at)
        intervals = []
        for i in range(1, len(sorted_transactions)):
            interval = (sorted_transactions[i].occurred_at - sorted_transactions[i-1].occurred_at).days
            intervals.append(interval)
        
        if len(intervals) >= 2:
            avg_interval = sum(intervals) / len(intervals)
            # 25-35일 간격이면 월간 구독으로 판단
            if 25 <= avg_interval <= 35:
                return True
        
        return False

    def _estimate_monthly_fee(self, transactions: List[CardPayment]) -> int:
        """거래 내역에서 월 요금 추정"""
        amounts = [t.amount for t in transactions]
        return int(sum(amounts) / len(amounts))

    def _estimate_next_billing_date(self, transactions: List[CardPayment]) -> date:
        """다음 청구일 추정"""
        if not transactions:
            return None
        
        # 가장 최근 거래일 기준으로 다음 달 같은 날짜 추정
        latest_transaction = max(transactions, key=lambda x: x.occurred_at)
        next_date = latest_transaction.occurred_at + timedelta(days=30)
        return next_date.date()

    def _get_first_transaction_date(self, transactions: List[CardPayment]) -> date:
        """첫 구독일 추정"""
        if not transactions:
            return None
        
        earliest_transaction = min(transactions, key=lambda x: x.occurred_at)
        return earliest_transaction.occurred_at.date()

    def _estimate_subscription_period(self, transactions: List[CardPayment]) -> int:
        """구독 기간 추정 (일 단위)"""
        if len(transactions) < 2:
            return None
        
        earliest = min(t.occurred_at for t in transactions)
        latest = max(t.occurred_at for t in transactions)
        return (latest - earliest).days

    def _normalize_service_name(self, merchant_name: str) -> str:
        """상점명을 표준화된 서비스명으로 변환"""
        # 대소문자 정규화
        normalized = merchant_name.strip().lower()
        
        # 일반적인 변형 처리
        name_mapping = {
            "netflix": "Netflix",
            "disney": "Disney+",
            "tving": "Tving",
            "wavve": "Wavve",
            "youtube": "YouTube Premium",
            "spotify": "Spotify",
            "apple music": "Apple Music",
            "melon": "Melon",
            "genie": "Genie",
            "chatgpt": "ChatGPT Plus",
            "notion": "Notion",
            "figma": "Figma",
            "adobe": "Adobe Creative Cloud",
            "microsoft": "Microsoft 365",
            "google workspace": "Google Workspace",
            "dropbox": "Dropbox",
            "slack": "Slack",
            "zoom": "Zoom",
            "playstation": "PlayStation Plus",
            "xbox": "Xbox Game Pass",
            "nintendo": "Nintendo Online",
            "steam": "Steam",
            "discord": "Discord Nitro",
            "twitch": "Twitch Turbo",
            "coursera": "Coursera",
            "udemy": "Udemy",
            "skillshare": "Skillshare",
            "duolingo": "Duolingo Plus",
            "babbel": "Babbel",
            "headspace": "Headspace",
            "calm": "Calm",
            "myfitnesspal": "MyFitnessPal",
            "strava": "Strava",
            "fitbit": "Fitbit Premium",
            "noom": "Noom"
        }
        
        for key, value in name_mapping.items():
            if key in normalized:
                return value
        
        # 매핑되지 않은 경우 원본명 반환 (첫 글자만 대문자)
        return merchant_name.strip().title()

    def _detect_subscriptions_llm(self, payments: List[CardPayment]) -> List[SubscriptionItem]:
        """LLM을 사용한 실제 구독 서비스 분석"""
        try:
            # 거래 데이터를 LLM이 이해할 수 있는 형태로 변환
            transactions_data = []
            for payment in payments:
                transactions_data.append({
                    "merchant": payment.merchant_name,
                    "amount": payment.amount,
                    "date": payment.occurred_at.isoformat(),
                    "category": payment.raw_category or "unknown"
                })
            
            # LLM 프롬프트 구성
            prompt = self._create_analysis_prompt(transactions_data)
            
            # LLM 호출
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "당신은 금융 거래 데이터를 분석하여 구독 서비스를 식별하는 전문가입니다."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # 일관된 결과를 위해 낮은 temperature
                max_tokens=2000
            )
            
            # LLM 응답 파싱
            analysis_result = self._parse_llm_response(response.choices[0].message.content)
            
            # 결과를 SubscriptionItem으로 변환
            return self._convert_to_subscription_items(analysis_result, payments)
            
        except Exception as e:
            print(f"LLM 분석 중 오류 발생: {e}")
            # 오류 발생 시 스텁 로직으로 fallback
            return self._detect_subscriptions_stub(payments)

    def _create_analysis_prompt(self, transactions: List[Dict]) -> str:
        """LLM 분석을 위한 프롬프트 생성"""
        transactions_text = "\n".join([
            f"- {t['merchant']}: {t['amount']:,}원 ({t['date']}) - {t['category']}"
            for t in transactions
        ])
        
        return f"""
당신은 금융 거래 데이터를 분석하여 구독 서비스를 식별하는 전문가입니다.

다음 거래 내역을 분석하여 구독 서비스인지 판단하고, 구독 서비스라면 상세 정보를 제공해주세요:

거래 내역:
{transactions_text}

분석 기준:
1. 구독 서비스 특징:
   - 반복적인 거래 (월간, 연간 등)
   - 일정한 금액 (변동 폭 20% 이내)
   - 서비스 제공업체 (OTT, 음악, 소프트웨어, 교육, 건강 등)

2. 구독 서비스 카테고리:
   - entertainment: Netflix, Disney+, YouTube Premium, Tving, Wavve
   - music: Spotify, Apple Music, Melon, Genie
   - software: ChatGPT Plus, Notion, Figma, Adobe, Microsoft 365, Google Workspace
   - gaming: PlayStation Plus, Xbox Game Pass, Nintendo Online, Steam, Discord
   - education: Coursera, Udemy, Skillshare, Duolingo, Babbel
   - health: Headspace, Calm, MyFitnessPal, Strava, Fitbit, Noom
   - other: 기타 구독 서비스

3. 신뢰도 기준:
   - 0.9-1.0: 명확한 구독 서비스 (Netflix, Spotify 등)
   - 0.7-0.8: 패턴 기반 구독 서비스
   - 0.5-0.6: 추정 구독 서비스

응답 형식 (JSON):
{{
  "subscriptions": [
    {{
      "service_name": "표준화된 서비스명",
      "category": "카테고리",
      "monthly_fee": 월요금,
      "confidence": 신뢰도,
      "transaction_indices": [거래인덱스리스트],
      "reasoning": "구독 서비스로 판단한 이유"
    }}
  ]
}}

JSON 형식으로만 응답해주세요.
"""

    def _parse_llm_response(self, response_text: str) -> Dict[str, Any]:
        """LLM 응답을 파싱하여 구조화된 데이터로 변환"""
        try:
            # JSON 부분 추출
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("JSON 형식을 찾을 수 없습니다")
            
            json_text = response_text[start_idx:end_idx]
            return json.loads(json_text)
            
        except (json.JSONDecodeError, ValueError) as e:
            print(f"LLM 응답 파싱 오류: {e}")
            print(f"응답 텍스트: {response_text}")
            return {"subscriptions": []}

    def _convert_to_subscription_items(self, analysis_result: Dict, payments: List[CardPayment]) -> List[SubscriptionItem]:
        """LLM 분석 결과를 SubscriptionItem으로 변환"""
        subscriptions = []
        
        for sub_data in analysis_result.get("subscriptions", []):
            # 거래 인덱스로 실제 거래 데이터 찾기
            transaction_indices = sub_data.get("transaction_indices", [])
            source_transactions = []
            
            for idx in transaction_indices:
                if 0 <= idx < len(payments):
                    source_transactions.append(payments[idx])
            
            if not source_transactions:
                continue
            
            # SubscriptionItem 생성
            subscription = SubscriptionItem(
                service_name=sub_data.get("service_name", "Unknown"),
                monthly_fee=sub_data.get("monthly_fee", 0),
                next_billing_date=self._estimate_next_billing_date(source_transactions),
                confidence=sub_data.get("confidence", 0.5),
                category=sub_data.get("category", "other"),
                source_transaction_ids=[t.transaction_id for t in source_transactions],
                first_subscription_date=self._get_first_transaction_date(source_transactions),
                subscription_period_days=self._estimate_subscription_period(source_transactions),
                total_spent=sum(t.amount for t in source_transactions),
                last_transaction_date=max(t.occurred_at for t in source_transactions)
            )
            
            subscriptions.append(subscription)
        
        return subscriptions

    def analyze_subscription_patterns(self, payments: List[CardPayment]) -> Dict[str, Any]:
        """구독 패턴 분석 (고급 기능)"""
        if not self.client:
            return {"status": "LLM not available", "patterns": []}
        
        try:
            # 패턴 분석을 위한 프롬프트
            pattern_prompt = f"""
다음 거래 데이터에서 구독 패턴을 분석해주세요:

거래 데이터:
{json.dumps([{
    "merchant": p.merchant_name,
    "amount": p.amount,
    "date": p.occurred_at.isoformat()
} for p in payments], indent=2)}

분석 요청사항:
1. 반복되는 거래 패턴 식별
2. 구독 주기 추정 (월간, 연간, 주간 등)
3. 비용 변동 패턴 분석
4. 구독 서비스 그룹화
5. 비용 최적화 제안

JSON 형식으로 응답해주세요.
"""
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "당신은 금융 거래 패턴을 분석하는 전문가입니다."},
                    {"role": "user", "content": pattern_prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            return {
                "status": "success",
                "patterns": self._parse_llm_response(response.choices[0].message.content)
            }
            
        except Exception as e:
            return {"status": "error", "error": str(e), "patterns": []}
