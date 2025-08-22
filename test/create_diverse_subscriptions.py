#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta
from app.auth_service import AuthService
from app.database.store import DatabaseStore
from app.database.connection import get_db
from app.schemas.auth import UserCreate
from app.schemas.main import SubscriptionItem

def create_diverse_subscriptions():
    """각 사용자별로 다양한 구독 서비스를 생성"""
    
    print("=== 다양한 구독 서비스 생성 ===\n")
    
    # 데이터베이스 세션 생성
    db = next(get_db())
    auth_service = AuthService(db)
    db_store = DatabaseStore()
    
    # 각 사용자별 구독 서비스 정의
    user_subscriptions = {
        "user1@test.com": [  # OTT 서비스 애호가 (entertainment 중심)
            {"service_name": "Netflix", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Disney+", "category": "entertainment", "monthly_fee": 9900},
            {"service_name": "YouTube Premium", "category": "entertainment", "monthly_fee": 10461},
            {"service_name": "Wavve", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Tving", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Apple Music", "category": "music", "monthly_fee": 5500},
            {"service_name": "Google Workspace", "category": "software", "monthly_fee": 4900}
        ],
        "user2@test.com": [  # 음악 서비스 전문가 (music 중심)
            {"service_name": "Spotify Premium", "category": "music", "monthly_fee": 11000},
            {"service_name": "Apple Music", "category": "music", "monthly_fee": 5500},
            {"service_name": "Melon", "category": "music", "monthly_fee": 8900},
            {"service_name": "Genie", "category": "music", "monthly_fee": 8900},
            {"service_name": "YouTube Music", "category": "music", "monthly_fee": 10461},
            {"service_name": "Netflix", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Notion", "category": "software", "monthly_fee": 8000},
            {"service_name": "Headspace", "category": "health", "monthly_fee": 12000}
        ],
        "user3@test.com": [  # 개발자 (software 중심)
            {"service_name": "ChatGPT Plus", "category": "software", "monthly_fee": 22000},
            {"service_name": "Notion", "category": "software", "monthly_fee": 8000},
            {"service_name": "Adobe Creative Cloud", "category": "software", "monthly_fee": 22000},
            {"service_name": "Figma", "category": "software", "monthly_fee": 12000},
            {"service_name": "GitHub Pro", "category": "software", "monthly_fee": 4000},
            {"service_name": "Spotify Premium", "category": "music", "monthly_fee": 11000},
            {"service_name": "YouTube Premium", "category": "entertainment", "monthly_fee": 10461},
            {"service_name": "Coursera Plus", "category": "education", "monthly_fee": 39000}
        ],
        "user4@test.com": [  # 게이머 (gaming 중심)
            {"service_name": "PlayStation Plus", "category": "gaming", "monthly_fee": 8900},
            {"service_name": "Xbox Game Pass", "category": "gaming", "monthly_fee": 13900},
            {"service_name": "Steam", "category": "gaming", "monthly_fee": 0},
            {"service_name": "Nintendo Online", "category": "gaming", "monthly_fee": 3600},
            {"service_name": "Twitch Prime", "category": "gaming", "monthly_fee": 9900},
            {"service_name": "Netflix", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Apple Music", "category": "music", "monthly_fee": 5500},
            {"service_name": "MyFitnessPal Premium", "category": "health", "monthly_fee": 8000}
        ],
        "user5@test.com": [  # 교육 서비스 (education 중심)
            {"service_name": "Coursera Plus", "category": "education", "monthly_fee": 39000},
            {"service_name": "Udemy", "category": "education", "monthly_fee": 22000},
            {"service_name": "Skillshare", "category": "education", "monthly_fee": 15000},
            {"service_name": "MasterClass", "category": "education", "monthly_fee": 18000},
            {"service_name": "LinkedIn Learning", "category": "education", "monthly_fee": 29000},
            {"service_name": "Netflix", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Spotify Premium", "category": "music", "monthly_fee": 11000},
            {"service_name": "ChatGPT Plus", "category": "software", "monthly_fee": 22000},
            {"service_name": "Headspace", "category": "health", "monthly_fee": 12000}
        ],
        "user6@test.com": [  # 건강/피트니스 (health 중심)
            {"service_name": "Headspace", "category": "health", "monthly_fee": 12000},
            {"service_name": "MyFitnessPal Premium", "category": "health", "monthly_fee": 8000},
            {"service_name": "Strava Premium", "category": "health", "monthly_fee": 6000},
            {"service_name": "Calm", "category": "health", "monthly_fee": 11000},
            {"service_name": "Noom", "category": "health", "monthly_fee": 45000},
            {"service_name": "Netflix", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Apple Music", "category": "music", "monthly_fee": 5500},
            {"service_name": "Notion", "category": "software", "monthly_fee": 8000},
            {"service_name": "Coursera Plus", "category": "education", "monthly_fee": 39000}
        ],
        "user7@test.com": [  # 미니멀 (다양한 카테고리, 적은 수량)
            {"service_name": "Google Workspace", "category": "software", "monthly_fee": 4900},
            {"service_name": "Dropbox Plus", "category": "software", "monthly_fee": 12000},
            {"service_name": "1Password", "category": "software", "monthly_fee": 4000},
            {"service_name": "Netflix", "category": "entertainment", "monthly_fee": 13900},
            {"service_name": "Spotify Premium", "category": "music", "monthly_fee": 11000},
            {"service_name": "Headspace", "category": "health", "monthly_fee": 12000}
        ],
        "user8@test.com": [  # 프리미엄 (모든 카테고리 균등 분포)
            {"service_name": "Adobe Creative Cloud", "category": "software", "monthly_fee": 22000},
            {"service_name": "Netflix Premium", "category": "entertainment", "monthly_fee": 17000},
            {"service_name": "Spotify Family", "category": "music", "monthly_fee": 14000},
            {"service_name": "YouTube Premium Family", "category": "entertainment", "monthly_fee": 14900},
            {"service_name": "Apple One", "category": "appstore", "monthly_fee": 16500},
            {"service_name": "Coursera Plus", "category": "education", "monthly_fee": 39000},
            {"service_name": "Noom", "category": "health", "monthly_fee": 45000},
            {"service_name": "PlayStation Plus", "category": "gaming", "monthly_fee": 8900}
        ]
    }
    
    created_users = []
    
    for email, subscriptions in user_subscriptions.items():
        try:
            print(f"사용자 생성 중: {email}")
            
            # 사용자 정보 설정
            user_info = {
                "email": email,
                "password": "test12345",
                "name": email.split('@')[0].title()
            }
            
            # 1. 사용자 계정 생성 (기존 사용자가 있으면 건너뛰기)
            try:
                user_data = UserCreate(
                    email=user_info['email'],
                    password=user_info['password'],
                    name=user_info['name']
                )
                
                user = auth_service.create_user(user_data)
                print(f"  ✓ 새 사용자 계정 생성 완료: {user.id}")
            except ValueError as e:
                if "이미 등록된 이메일" in str(e):
                    # 기존 사용자 찾기
                    from app.database.connection import UserDB
                    existing_user = db.query(UserDB).filter(UserDB.email == email).first()
                    if existing_user:
                        user = existing_user
                        print(f"  ✓ 기존 사용자 사용: {user.id}")
                    else:
                        print(f"  ✗ 사용자 찾기 실패: {email}")
                        continue
                else:
                    raise e
            
            created_users.append(user)
            
            # 2. 구독 서비스 생성
            subscription_items = []
            for sub_info in subscriptions:
                subscription = SubscriptionItem(
                    service_name=sub_info["service_name"],
                    monthly_fee=sub_info["monthly_fee"],
                    category=sub_info["category"],
                    confidence=0.9,
                    next_billing_date=(datetime.now() + timedelta(days=30)).date(),
                    first_subscription_date=(datetime.now() - timedelta(days=60)).date(),
                    subscription_period_days=30,
                    total_spent=sub_info["monthly_fee"] * 2,
                    last_transaction_date=datetime.now(),
                    auto_renewal=True,
                    is_active=True
                )
                subscription_items.append(subscription)
            
            # 3. 구독 서비스 저장
            db_store.save_subscriptions(subscription_items, user.id)
            print(f"  ✓ 구독 서비스 생성 완료: {len(subscription_items)}개")
            
            # 4. 구독 서비스 목록 출력
            print("  - 생성된 구독 서비스:")
            for sub in subscription_items:
                print(f"    * {sub.service_name} ({sub.category}) - {sub.monthly_fee:,}원")
            
            print()
            
        except Exception as e:
            print(f"  ✗ 오류 발생: {str(e)}")
            print()
    
    # 생성된 사용자 목록 출력
    print("=== 생성된 테스트 사용자 목록 ===")
    print("대시보드에서 다음 계정으로 로그인하여 다양한 데이터를 확인할 수 있습니다:\n")
    
    for user in created_users:
        summary = db_store.get_subscription_summary(user.id)
        print(f"📧 이메일: {user.email}")
        print(f"🔑 비밀번호: test12345")
        print(f"👤 이름: {user.name}")
        print(f"💳 구독 서비스: {summary['total_subscriptions']}개")
        print(f"💰 월 총 비용: {summary['total_monthly_cost']:,}원")
        
        if summary['category_breakdown']:
            print("📊 카테고리별:")
            for category, cost in summary['category_breakdown'].items():
                print(f"   - {category}: {cost:,}원")
        
        print()
    
    # 전체 통계
    if created_users:
        print("=== 전체 통계 ===")
        total_users = len(created_users)
        total_subscriptions = sum(db_store.get_subscription_summary(user.id)['total_subscriptions'] for user in created_users)
        total_cost = sum(db_store.get_subscription_summary(user.id)['total_monthly_cost'] for user in created_users)
        
        print(f"총 사용자: {total_users}명")
        print(f"총 구독 서비스: {total_subscriptions}개")
        print(f"총 월 비용: {total_cost:,}원")
        print(f"평균 구독 수: {total_subscriptions / total_users:.1f}개/사용자")
        print(f"평균 월 비용: {total_cost / total_users:,.0f}원/사용자")
    else:
        print("생성된 사용자가 없습니다.")
    
    # 데이터베이스 연결 종료
    db.close()
    db_store.close()
    
    print("\n=== 다양한 구독 서비스 생성 완료 ===")
    if created_users:
        print("이제 대시보드에서 위의 계정으로 로그인하여 다양한 구독 패턴을 확인할 수 있습니다!")
    else:
        print("사용자 생성에 실패했습니다. 오류를 확인해주세요.")

if __name__ == "__main__":
    create_diverse_subscriptions()
