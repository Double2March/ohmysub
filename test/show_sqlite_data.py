#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
from datetime import datetime
import json

def format_money(amount):
    """금액을 한국어 형식으로 포맷팅"""
    if amount is None:
        return "0원"
    return f"{amount:,}원"

def format_date(date_str):
    """날짜를 읽기 쉽게 포맷팅"""
    if not date_str:
        return "없음"
    try:
        if isinstance(date_str, str):
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        else:
            dt = date_str
        return dt.strftime("%Y-%m-%d %H:%M")
    except:
        return str(date_str)

def show_sqlite_data():
    """SQLite 데이터베이스의 모든 데이터를 깔끔하게 출력"""
    print("🗄️ SQLite 데이터베이스 내용")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('ohmysub.db')
        cursor = conn.cursor()
        
        # 1. 사용자 정보
        print("\n👤 사용자 정보")
        print("-" * 30)
        cursor.execute("SELECT id, email, name, created_at FROM users")
        users = cursor.fetchall()
        if users:
            for user in users:
                print(f"ID: {user[0]}")
                print(f"이메일: {user[1]}")
                print(f"이름: {user[2]}")
                print(f"가입일: {format_date(user[3])}")
                print()
        else:
            print("사용자 데이터가 없습니다.")
        
        # 2. 카드 거래 내역
        print("💳 카드 거래 내역")
        print("-" * 30)
        cursor.execute("""
            SELECT transaction_id, occurred_at, amount, merchant_name, card_company, currency
            FROM card_payments 
            ORDER BY occurred_at DESC
        """)
        payments = cursor.fetchall()
        if payments:
            print(f"총 거래 수: {len(payments)}건")
            print()
            for i, payment in enumerate(payments[:10], 1):  # 최근 10건만
                print(f"{i}. {payment[3]} ({payment[4]})")
                print(f"   금액: {format_money(payment[2])} {payment[5]}")
                print(f"   거래일: {format_date(payment[1])}")
                print(f"   거래ID: {payment[0]}")
                print()
            if len(payments) > 10:
                print(f"... 외 {len(payments) - 10}건 더")
        else:
            print("거래 내역이 없습니다.")
        
        # 3. 구독 서비스 정보
        print("📱 구독 서비스 정보")
        print("-" * 30)
        cursor.execute("""
            SELECT service_name, monthly_fee, category, confidence, next_billing_date, 
                   first_subscription_date, total_spent, is_active
            FROM subscription_items 
            ORDER BY monthly_fee DESC
        """)
        subscriptions = cursor.fetchall()
        if subscriptions:
            total_cost = sum(sub[1] for sub in subscriptions if sub[1])
            print(f"총 구독 서비스: {len(subscriptions)}개")
            print(f"월 총 비용: {format_money(total_cost)}")
            print()
            
            for i, sub in enumerate(subscriptions, 1):
                print(f"{i}. {sub[0]}")
                print(f"   월 요금: {format_money(sub[1])}")
                print(f"   카테고리: {sub[2] or '미분류'}")
                print(f"   신뢰도: {sub[3]:.1%}" if sub[3] else "   신뢰도: 없음")
                print(f"   다음 결제일: {format_date(sub[4])}")
                print(f"   첫 구독일: {format_date(sub[5])}")
                print(f"   총 지출: {format_money(sub[6])}")
                print(f"   활성화: {'예' if sub[7] else '아니오'}")
                print()
        else:
            print("구독 서비스가 없습니다.")
        
        # 4. 구독-거래 연결 정보
        print("🔗 구독-거래 연결 정보")
        print("-" * 30)
        cursor.execute("""
            SELECT si.service_name, cp.merchant_name, cp.amount, cp.occurred_at
            FROM subscription_transactions st
            JOIN subscription_items si ON st.subscription_id = si.id
            JOIN card_payments cp ON st.transaction_id = cp.transaction_id
            ORDER BY cp.occurred_at DESC
        """)
        links = cursor.fetchall()
        if links:
            print(f"총 연결 수: {len(links)}건")
            print()
            for i, link in enumerate(links[:10], 1):  # 최근 10건만
                print(f"{i}. {link[0]} ← {link[1]}")
                print(f"   금액: {format_money(link[2])}")
                print(f"   거래일: {format_date(link[3])}")
                print()
            if len(links) > 10:
                print(f"... 외 {len(links) - 10}건 더")
        else:
            print("구독-거래 연결이 없습니다.")
        
        # 5. 알림 정보
        print("🔔 알림 정보")
        print("-" * 30)
        cursor.execute("""
            SELECT title, message, type, priority, status, created_at
            FROM notifications 
            ORDER BY created_at DESC
        """)
        notifications = cursor.fetchall()
        if notifications:
            print(f"총 알림 수: {len(notifications)}건")
            print()
            for i, notif in enumerate(notifications[:5], 1):  # 최근 5건만
                print(f"{i}. {notif[0]}")
                print(f"   메시지: {notif[1]}")
                print(f"   타입: {notif[2]}")
                print(f"   우선순위: {notif[3]}")
                print(f"   상태: {notif[4]}")
                print(f"   생성일: {format_date(notif[5])}")
                print()
            if len(notifications) > 5:
                print(f"... 외 {len(notifications) - 5}건 더")
        else:
            print("알림이 없습니다.")
        
        # 6. 통계 요약
        print("📊 데이터 통계")
        print("-" * 30)
        
        # 각 테이블의 레코드 수
        tables = ['users', 'card_payments', 'subscription_items', 'subscription_transactions', 'notifications']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table}: {count}건")
        
        # 카테고리별 구독 서비스 수
        cursor.execute("""
            SELECT category, COUNT(*) as count, SUM(monthly_fee) as total_cost
            FROM subscription_items 
            WHERE category IS NOT NULL
            GROUP BY category 
            ORDER BY total_cost DESC
        """)
        categories = cursor.fetchall()
        if categories:
            print("\n카테고리별 구독 서비스:")
            for cat in categories:
                print(f"  {cat[0]}: {cat[1]}개 ({format_money(cat[2])})")
        
        conn.close()
        print("\n✅ 데이터 출력 완료!")
        
    except FileNotFoundError:
        print("❌ ohmysub.db 파일을 찾을 수 없습니다.")
        print("데이터베이스가 초기화되지 않았거나 파일이 삭제되었습니다.")
    except Exception as e:
        print(f"❌ 오류 발생: {e}")

if __name__ == "__main__":
    show_sqlite_data()
