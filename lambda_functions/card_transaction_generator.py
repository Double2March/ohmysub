import json
import random
import boto3
from datetime import datetime, timedelta
from typing import Dict, List, Any
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# 구독 서비스 정의 (API 스키마 기반) - 서비스별 고유 가격 설정
SUBSCRIPTION_SERVICES = {
    "music": {
        "spotify": {
            "name": "Spotify",
            "category": "music",
            "price_types": {
                "basic": {"price": 11000, "name": "베이직"},
                "standard": {"price": 14000, "name": "스탠다드"},
                "premium": {"price": 17000, "name": "프리미엄"}
            }
        },
        "genie": {
            "name": "Genie Music",
            "category": "music",
            "price_types": {
                "basic": {"price": 8900, "name": "베이직"},
                "standard": {"price": 11900, "name": "스탠다드"},
                "premium": {"price": 14900, "name": "프리미엄"}
            }
        },
        "melon": {
            "name": "Melon",
            "category": "music",
            "price_types": {
                "basic": {"price": 7900, "name": "베이직"},
                "standard": {"price": 10900, "name": "스탠다드"},
                "premium": {"price": 13900, "name": "프리미엄"}
            }
        }
    },
    "ott": {
        "netflix": {
            "name": "Netflix",
            "category": "ott",
            "price_types": {
                "basic": {"price": 9900, "name": "베이직"},
                "standard": {"price": 13900, "name": "스탠다드"},
                "premium": {"price": 17000, "name": "프리미엄"}
            }
        },
        "wavve": {
            "name": "Wavve",
            "category": "ott",
            "price_types": {
                "basic": {"price": 8900, "name": "베이직"},
                "standard": {"price": 12900, "name": "스탠다드"},
                "premium": {"price": 16000, "name": "프리미엄"}
            }
        },
        "tving": {
            "name": "Tving",
            "category": "ott",
            "price_types": {
                "basic": {"price": 7900, "name": "베이직"},
                "standard": {"price": 11900, "name": "스탠다드"},
                "premium": {"price": 15000, "name": "프리미엄"}
            }
        }
    },
    "shopping": {
        "baemin": {
            "name": "Baemin",
            "category": "shopping",
            "price_types": {
                "standard": {"price": 4900, "name": "스탠다드"}  # 배민 회원권만
            }
        },
        "yogiyo": {
            "name": "Yogiyo",
            "category": "shopping",
            "price_types": {
                "standard": {"price": 3900, "name": "스탠다드"}  # 요기요 회원권만
            }
        },
        "coupang": {
            "name": "Coupang",
            "category": "shopping",
            "price_types": {
                "standard": {"price": 2900, "name": "스탠다드"}  # 쿠팡 회원권만
            }
        }
    },
    "streaming": {
        "youtubePremium": {
            "name": "YouTube Premium",
            "category": "streaming",
            "price_types": {
                "basic": {"price": 10461, "name": "베이직"},
                "standard": {"price": 13461, "name": "스탠다드"},
                "premium": {"price": 16461, "name": "프리미엄"}
            }
        },
        "spotv": {
            "name": "SPOTV",
            "category": "streaming",
            "price_types": {
                "basic": {"price": 12000, "name": "베이직"},
                "standard": {"price": 15000, "name": "스탠다드"},
                "premium": {"price": 18000, "name": "프리미엄"}
            }
        }
    },
    "tools": {
        "claude": {
            "name": "Claude",
            "category": "tools",
            "price_types": {
                "basic": {"price": 15000, "name": "베이직"},
                "standard": {"price": 22000, "name": "스탠다드"},
                "premium": {"price": 30000, "name": "프리미엄"}
            }
        },
        "openai": {
            "name": "ChatGPT",
            "category": "tools",
            "price_types": {
                "basic": {"price": 16000, "name": "베이직"},
                "standard": {"price": 23000, "name": "스탠다드"},
                "premium": {"price": 31000, "name": "프리미엄"}
            }
        },
        "gemini": {
            "name": "Google Gemini",
            "category": "tools",
            "price_types": {
                "basic": {"price": 17000, "name": "베이직"},
                "standard": {"price": 24000, "name": "스탠다드"},
                "premium": {"price": 32000, "name": "프리미엄"}
            }
        }
    }
}

# 일반 결제 상점들
GENERAL_MERCHANTS = [
    {"name": "스타벅스", "category": "food", "price_range": (4000, 8000)},
    {"name": "맥도날드", "category": "food", "price_range": (8000, 15000)},
    {"name": "올리브영", "category": "beauty", "price_range": (15000, 50000)},
    {"name": "GS25", "category": "convenience", "price_range": (3000, 15000)},
    {"name": "CU", "category": "convenience", "price_range": (3000, 15000)},
    {"name": "이마트", "category": "grocery", "price_range": (20000, 100000)},
    {"name": "홈플러스", "category": "grocery", "price_range": (20000, 100000)},
    {"name": "롯데마트", "category": "grocery", "price_range": (20000, 100000)},
    {"name": "교보문고", "category": "books", "price_range": (15000, 50000)},
    {"name": "YES24", "category": "books", "price_range": (15000, 50000)},
    {"name": "CGV", "category": "entertainment", "price_range": (12000, 20000)},
    {"name": "롯데시네마", "category": "entertainment", "price_range": (12000, 20000)},
    {"name": "메가박스", "category": "entertainment", "price_range": (12000, 20000)},
    {"name": "네이버페이", "category": "payment", "price_range": (1000, 50000)},
    {"name": "카카오페이", "category": "payment", "price_range": (1000, 50000)},
    {"name": "토스", "category": "payment", "price_range": (1000, 50000)},
    {"name": "우리은행", "category": "banking", "price_range": (0, 5000)},
    {"name": "신한은행", "category": "banking", "price_range": (0, 5000)},
    {"name": "KB국민은행", "category": "banking", "price_range": (0, 5000)},
    {"name": "하나은행", "category": "banking", "price_range": (0, 5000)},
    {"name": "NH농협은행", "category": "banking", "price_range": (0, 5000)}
]

# 카드사별 코드 매핑
BANK_CODES = {
    "KB": "kb",
    "SA": "sa", 
    "HY": "hy",
    "NH": "nh",
    "KA": "ka"
}

def generate_api_tran_id():
    """API 거래 고유번호 생성"""
    import uuid
    return str(uuid.uuid4())

def generate_bank_tran_id(bank_code: str):
    """은행 거래 고유번호 생성"""
    import uuid
    return f"{bank_code.upper()}{str(uuid.uuid4()).replace('-', '')[:16]}"

def generate_random_date(start_date: datetime, end_date: datetime):
    """랜덤 날짜 생성"""
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randrange(days_between)
    return start_date + timedelta(days=random_days)

def generate_subscription_transaction(service_info: Dict, price_type: str, bank_code: str, user_id: str, transaction_date: datetime):
    """구독 서비스 거래 데이터 생성"""
    api_tran_id = generate_api_tran_id()
    bank_tran_id = generate_bank_tran_id(bank_code)
    
    # 구독 타입별 가격 정보 가져오기
    price_info = service_info["price_types"][price_type]
    price = price_info["price"]
    price_name = price_info["name"]
    
    return {
        "api_tran_id": api_tran_id,
        "api_tran_dtm": transaction_date.strftime("%Y%m%d%H%M%S%f")[:-3],
        "rsp_code": "A0000",
        "rsp_message": "",
        "bank_tran_id": bank_tran_id,
        "bank_tran_date": transaction_date.strftime("%Y%m%d"),
        "bank_code_tran": BANK_CODES.get(bank_code.upper(), bank_code.lower()),
        "bank_rsp_code": "000",
        "bank_rsp_message": "",
        "user_seq_no": user_id,
        "next_page_yn": "N",
        "befor_inquiry_trace_info": "",
        "bill_cnt": "1",
        "bill_list": [{
            "charge_month": transaction_date.strftime("%Y%m"),
            "settlement_seq_no": "001",
            "card_id": f"card_{bank_code.lower()}_{random.randint(1000, 9999)}",
            "charge_amt": str(price),
            "settlement_day": str(transaction_date.day),
            "settlement_date": transaction_date.strftime("%Y%m%d"),
            "credit_check_type": "01",  # 신용카드
            "subscription_info": {
                "service_name": service_info["name"],
                "category": service_info["category"],
                "price_type": price_type,
                "price_name": price_name,
                "billing_type": "monthly"
            }
        }]
    }

def generate_general_transaction(merchant: Dict, bank_code: str, user_id: str, transaction_date: datetime):
    """일반 거래 데이터 생성"""
    api_tran_id = generate_api_tran_id()
    bank_tran_id = generate_bank_tran_id(bank_code)
    
    # 랜덤 금액 생성
    min_price, max_price = merchant["price_range"]
    amount = random.randint(min_price, max_price)
    
    return {
        "api_tran_id": api_tran_id,
        "api_tran_dtm": transaction_date.strftime("%Y%m%d%H%M%S%f")[:-3],
        "rsp_code": "A0000",
        "rsp_message": "",
        "bank_tran_id": bank_tran_id,
        "bank_tran_date": transaction_date.strftime("%Y%m%d"),
        "bank_code_tran": BANK_CODES.get(bank_code.upper(), bank_code.lower()),
        "bank_rsp_code": "000",
        "bank_rsp_message": "",
        "user_seq_no": user_id,
        "next_page_yn": "N",
        "befor_inquiry_trace_info": "",
        "bill_cnt": "1",
        "bill_list": [{
            "charge_month": transaction_date.strftime("%Y%m"),
            "settlement_seq_no": "001",
            "card_id": f"card_{bank_code.lower()}_{random.randint(1000, 9999)}",
            "charge_amt": str(amount),
            "settlement_day": str(transaction_date.day),
            "settlement_date": transaction_date.strftime("%Y%m%d"),
            "credit_check_type": random.choice(["01", "02"])  # 신용카드 또는 체크카드
        }]
    }

def generate_card_transactions(bank_code: str, user_id: str, months: int = 3):
    """카드사별 거래 데이터 생성"""
    transactions = []
    
    # 최근 N개월 데이터 생성
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)
    
    # 구독 서비스 선택 (최소 5개, 최대 8개)
    subscription_count = random.randint(5, 8)
    selected_subscriptions = []
    
    # 각 카테고리에서 랜덤 선택
    for category, services in SUBSCRIPTION_SERVICES.items():
        if len(selected_subscriptions) < subscription_count:
            service_name = random.choice(list(services.keys()))
            service_info = services[service_name]
            
            # 구독 타입 선택 (shopping은 standard만, 나머지는 랜덤)
            if category == "shopping":
                price_type = "standard"
            else:
                price_type = random.choice(list(service_info["price_types"].keys()))
            
            # 각 구독 서비스마다 고유한 결제일 설정 (1-28일 중 랜덤)
            billing_day = random.randint(1, 28)
            
            selected_subscriptions.append({
                "name": service_name,
                "info": service_info,
                "price_type": price_type,
                "billing_day": billing_day
            })
    
    # 구독 서비스 거래 생성 (2개월 이상 1달 간격으로 같은 날짜에 동일한 가격으로)
    for month in range(months):
        month_date = end_date - timedelta(days=month * 30)
        
        for subscription in selected_subscriptions:
            # 구독 서비스 거래 - 동일한 날짜에 동일한 가격으로 결제
            transaction_date = month_date.replace(day=subscription["billing_day"])
            if start_date <= transaction_date <= end_date:
                transaction = generate_subscription_transaction(
                    subscription["info"],
                    subscription["price_type"],  # 구독 타입 전달
                    bank_code, 
                    user_id, 
                    transaction_date
                )
                transactions.append(transaction)
    
    # 일반 거래 생성 (랜덤)
    general_transaction_count = random.randint(20, 40)
    for _ in range(general_transaction_count):
        transaction_date = generate_random_date(start_date, end_date)
        merchant = random.choice(GENERAL_MERCHANTS)
        
        transaction = generate_general_transaction(
            merchant, 
            bank_code, 
            user_id, 
            transaction_date
        )
        transactions.append(transaction)
    
    # 날짜순 정렬
    transactions.sort(key=lambda x: x["bank_tran_date"], reverse=True)
    
    return transactions

def lambda_handler(event, context):
    """람다 함수 핸들러"""
    try:
        logger.info(f"Event: {json.dumps(event)}")
        
        # 입력 파라미터 파싱
        body = event.get('body', '{}')
        if isinstance(body, str):
            body = json.loads(body)
        
        companies = body.get('companies', [])  # 카드사 리스트
        user_id = body.get('user_id', 'user1@test.com')
        months = body.get('months', 3)  # 생성할 월 수
        
        if not companies:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'companies parameter is required'
                })
            }
        
        # 지원하는 카드사 확인
        supported_banks = ["KB", "SA", "HY", "NH", "KA"]
        invalid_banks = [bank for bank in companies if bank.upper() not in supported_banks]
        
        if invalid_banks:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': f'Unsupported banks: {invalid_banks}. Supported: {supported_banks}'
                })
            }
        
        # 각 카드사별 거래 데이터 생성
        result = {}
        
        for bank_code in companies:
            logger.info(f"Generating transactions for bank: {bank_code}")
            
            # 해당 카드사의 거래 데이터 생성
            transactions = generate_card_transactions(
                bank_code.upper(), 
                user_id, 
                months
            )
            
            result[bank_code.upper()] = {
                'bank_code': bank_code.upper(),
                'user_id': user_id,
                'total_transactions': len(transactions),
                'months': months,
                'transactions': transactions
            }
            
            logger.info(f"Generated {len(transactions)} transactions for {bank_code}")
        
        # 응답 구성
        response_body = {
            'success': True,
            'message': f'Generated card transactions for {len(companies)} banks',
            'data': result,
            'summary': {
                'total_banks': len(companies),
                'total_transactions': sum(len(data['transactions']) for data in result.values()),
                'generated_at': datetime.now().isoformat()
            }
        }
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps(response_body, ensure_ascii=False, indent=2)
        }
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': f'Internal server error: {str(e)}'
            })
        }

# 테스트용 함수
def test_generator():
    """로컬 테스트용 함수"""
    test_event = {
        'body': json.dumps({
            'companies': ['KB', 'SA'],
            'user_id': 'user1@test.com',
            'months': 2
        })
    }
    
    result = lambda_handler(test_event, None)
    print(json.dumps(json.loads(result['body']), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    test_generator()
