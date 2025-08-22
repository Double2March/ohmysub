from datetime import datetime, timedelta
from typing import List, Dict
import random


class OpenBankingClientStub:
    def fetch_transactions(self, user_id: str) -> List[Dict]:
        now = datetime.utcnow()
        merchants = [
            # OTT 서비스
            ("Netflix", 13500),
            ("Disney+", 9900),
            ("Tving", 13900),
            ("Wavve", 13900),
            ("Watcha", 12900),
            ("Apple TV+", 6500),
            ("Amazon Prime", 4900),
            
            # 음악 서비스
            ("YouTube Music", 14900),
            ("Spotify", 10900),
            ("Apple Music", 10900),
            ("Melon", 8900),
            ("Genie", 8900),
            ("FLO", 8900),
            ("Bugs", 8900),
            
            # AI/생산성 서비스
            ("ChatGPT Plus", 20000),
            ("Notion", 8000),
            ("Figma", 12000),
            ("Slack", 8500),
            ("Zoom", 15000),
            ("Microsoft 365", 12000),
            ("Google Workspace", 7500),
            
            # 게임/엔터테인먼트
            ("Steam", 5000),
            ("PlayStation Plus", 4500),
            ("Xbox Game Pass", 12900),
            ("Nintendo Online", 2400),
            ("Twitch Turbo", 12000),
            
            # 교육/학습
            ("Coursera", 49000),
            ("Udemy", 15000),
            ("Skillshare", 15000),
            ("Duolingo Plus", 12000),
            ("Babbel", 15000),
            
            # 건강/운동
            ("Peloton", 45000),
            ("MyFitnessPal", 12000),
            ("Headspace", 12000),
            ("Calm", 12000),
            ("Fitbit Premium", 10000),
            
            # 기타 인기 서비스
            ("Dropbox", 12000),
            ("1Password", 3000),
            ("Grammarly", 12000),
            ("Canva Pro", 12000),
            ("Adobe Creative Cloud", 22000),
        ]
        results: List[Dict] = []
        for i in range(12):
            merchant, base_amount = random.choice(merchants)
            occurred = now - timedelta(days=random.randint(1, 60))
            results.append(
                {
                    "bank": "stub-bank",
                    "transaction_id": f"tx_{user_id}_{i}",
                    "occurred_at": occurred.isoformat(),
                    "amount": base_amount + random.randint(-500, 500),
                    "currency": "KRW",
                    "merchant": merchant,
                    "card_company": random.choice(["KB", "Shinhan", "Hyundai"]),
                    "account_number_masked": "1234-****-****-5678",
                    "category": self._get_category_for_merchant(merchant),
                }
            )
        return results
    
    def _get_category_for_merchant(self, merchant: str) -> str:
        """상점명에 따른 카테고리 매핑"""
        category_mapping = {
            # OTT 서비스
            "Netflix": "ott",
            "Disney+": "ott", 
            "Tving": "ott",
            "Wavve": "ott",
            "Watcha": "ott",
            "Apple TV+": "ott",
            "Amazon Prime": "ott",
            
            # 음악 서비스
            "YouTube Music": "music",
            "Spotify": "music",
            "Apple Music": "music",
            "Melon": "music",
            "Genie": "music",
            "FLO": "music",
            "Bugs": "music",
            
            # AI/생산성 서비스
            "ChatGPT Plus": "ai_productivity",
            "Notion": "ai_productivity",
            "Figma": "ai_productivity",
            "Slack": "ai_productivity",
            "Zoom": "ai_productivity",
            "Microsoft 365": "ai_productivity",
            "Google Workspace": "ai_productivity",
            
            # 게임/엔터테인먼트
            "Steam": "gaming",
            "PlayStation Plus": "gaming",
            "Xbox Game Pass": "gaming",
            "Nintendo Online": "gaming",
            "Twitch Turbo": "gaming",
            
            # 교육/학습
            "Coursera": "education",
            "Udemy": "education",
            "Skillshare": "education",
            "Duolingo Plus": "education",
            "Babbel": "education",
            
            # 건강/운동
            "Peloton": "health_fitness",
            "MyFitnessPal": "health_fitness",
            "Headspace": "health_fitness",
            "Calm": "health_fitness",
            "Fitbit Premium": "health_fitness",
            
            # 기타 인기 서비스
            "Dropbox": "storage_tools",
            "1Password": "security",
            "Grammarly": "productivity",
            "Canva Pro": "design",
            "Adobe Creative Cloud": "design",
        }
        
        return category_mapping.get(merchant, "other")
