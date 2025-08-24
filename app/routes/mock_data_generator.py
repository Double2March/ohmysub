"""
모의 구독 데이터 생성 모듈

실제 Bedrock Agent와 람다 함수 없이 테스트용 구독 데이터를 생성합니다.
"""

from datetime import datetime, timedelta
import random
from typing import List, Dict, Any


def generate_mock_subscription_data(company: List[str], user_id: str = "") -> Dict[str, Any]:
    """
    모의 구독 데이터 생성 함수
    
    Args:
        company: 은행 리스트 (예: ["kb", "sa", "hy"])
        user_id: 사용자 ID
        
    Returns:
        구독 데이터 딕셔너리
    """
    # 은행 코드 매핑
    bank_mapping = {
        "kb": "KB",
        "sa": "SA", 
        "hy": "HY",
        "nh": "NH",
        "ka": "KA"
    }
    
    # 구독 서비스 정의 (람다 함수와 동일한 가격)
    subscription_services = {
        "ott": {
            "netflix": {"price": 13900, "icon": "netflix"},
            "wavve": {"price": 16000, "icon": "wavve"},
            "tving": {"price": 15000, "icon": "tving"}
        },
        "music": {
            "melon": {"price": 7900, "icon": "melon"},
            "spotify": {"price": 14000, "icon": "spotify"},
            "genie": {"price": 14900, "icon": "genie"}
        },
        "streaming": {
            "youtubePremium": {"price": 13461, "icon": "youtube_premium"},
            "spotv": {"price": 12000, "icon": "spotv"}
        },
        "shopping": {
            "baemin": {"price": 4900, "icon": "baemin"},
            "coupang": {"price": 2900, "icon": "coupang"}
        },
        "tools": {
            "claude": {"price": 30000, "icon": "claude"},
            "openai": {"price": 23000, "icon": "openai"}
        }
    }
    
    def generate_pay_list(service_name: str, service_info: dict, bank_code: str, months: int = 3) -> List[Dict[str, Any]]:
        """결제 내역 리스트 생성"""
        pay_list = []
        base_date = datetime.now()
        
        # 랜덤 결제일 설정 (1-28일)
        billing_day = random.randint(1, 28)
        
        for i in range(months, 0, -1):
            # 결제 시작일 (과거부터)
            pay_start = base_date - timedelta(days=30 * i)
            pay_start = pay_start.replace(day=billing_day)
            
            # 다음 결제일
            pay_next = pay_start + timedelta(days=30)
            
            # 구독 타입 랜덤 선택
            price_types = ["basic", "standard", "premium"]
            price_type = random.choice(price_types)
            
            # 가격 조정 (타입별)
            base_price = service_info["price"]
            if price_type == "basic":
                price = int(base_price * 0.8)
            elif price_type == "standard":
                price = base_price
            else:  # premium
                price = int(base_price * 1.2)
            
            # 구독 타입명
            price_names = {
                "basic": "베이직",
                "standard": "스탠다드", 
                "premium": "프리미엄"
            }
            
            # 결제 주기 (대부분 월간, 일부 연간)
            billing_type = "monthly" if random.random() > 0.1 else "yearly"
            billing_name = "월간구독" if billing_type == "monthly" else "연간구독"
            
            # 연간 구독인 경우 가격 조정
            if billing_type == "yearly":
                price = int(price * 12 * 0.8)  # 20% 할인
            
            pay_list.append({
                "id": str(i),
                "pay_start": pay_start.strftime("%Y-%m-%d"),
                "pay_next": pay_next.strftime("%Y-%m-%d"),
                "price_type": price_type,
                "price_name": price_names[price_type],
                "billing_type": billing_type,
                "billing_name": billing_name,
                "price": str(price),
                "currency": "KRW",
                "company": bank_mapping.get(bank_code.lower(), bank_code.upper()),
            })
        
        return pay_list
    
    # 결과 데이터 구조
    result = {"sub_category": {}}
    
    # 각 카테고리별로 서비스 생성
    for category, services in subscription_services.items():
        result["sub_category"][category] = []
        
        # 각 서비스별로 데이터 생성
        for service_name, service_info in services.items():
            # 입력받은 은행 리스트에서만 랜덤 선택
            if company:
                selected_bank = random.choice(company)
            else:
                # 은행이 지정되지 않은 경우 기본값 사용
                selected_bank = "kb"
            
            # 결제 내역 생성
            pay_list = generate_pay_list(service_name, service_info, selected_bank)
            
            from app.services.icon_service import get_icon
            # 서비스 데이터 추가
            service_data = {
                service_name: {
                    "icon": get_icon(service_name),
                    "pay_list": pay_list
                }
            }
            
            result["sub_category"][category].append(service_data)

    return result


def generate_simple_mock_data(company: List[str], user_id: str = "", months: int = 3) -> Dict[str, Any]:
    """
    간단한 모의 구독 데이터 생성 함수
    
    Args:
        company: 은행 리스트
        user_id: 사용자 ID
        months: 생성할 월 수
        
    Returns:
        간단한 구독 데이터 딕셔너리
    """
    return generate_mock_subscription_data(company, user_id)


def generate_custom_mock_data(
    company: List[str], 
    user_id: str = "", 
    months: int = 3,
    categories: List[str] = None,
    custom_services: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    커스텀 모의 구독 데이터 생성 함수
    
    Args:
        company: 은행 리스트
        user_id: 사용자 ID
        months: 생성할 월 수
        categories: 생성할 카테고리 리스트 (None이면 모든 카테고리)
        custom_services: 커스텀 서비스 정의
        
    Returns:
        커스텀 구독 데이터 딕셔너리
    """
    # 기본 서비스 정의
    default_services = {
        "ott": {
            "netflix": {"price": 13900, "icon": "netflix"},
            "wavve": {"price": 16000, "icon": "wavve"},
            "tving": {"price": 15000, "icon": "tving"}
        },
        "music": {
            "melon": {"price": 7900, "icon": "melon"},
            "spotify": {"price": 14000, "icon": "spotify"},
            "genie": {"price": 14900, "icon": "genie"}
        },
        "streaming": {
            "youtubePremium": {"price": 13461, "icon": "youtube_premium"},
            "spotv": {"price": 12000, "icon": "spotv"}
        },
        "shopping": {
            "baemin": {"price": 4900, "icon": "baemin"},
            "coupang": {"price": 2900, "icon": "coupang"}
        },
        "tools": {
            "claude": {"price": 30000, "icon": "claude"},
            "openai": {"price": 23000, "icon": "openai"}
        }
    }
    
    # 커스텀 서비스가 있으면 병합
    if custom_services:
        for category, services in custom_services.items():
            if category in default_services:
                default_services[category].update(services)
            else:
                default_services[category] = services
    
    # 카테고리 필터링
    if categories:
        filtered_services = {k: v for k, v in default_services.items() if k in categories}
    else:
        filtered_services = default_services
    
    # 은행 코드 매핑
    bank_mapping = {
        "kb": "KB",
        "sa": "SA", 
        "hy": "HY",
        "nh": "NH",
        "ka": "KA"
    }
    
    def generate_pay_list(service_name: str, service_info: dict, bank_code: str, months: int = 3) -> List[Dict[str, Any]]:
        """결제 내역 리스트 생성"""
        pay_list = []
        base_date = datetime.now()
        
        # 랜덤 결제일 설정 (1-28일)
        billing_day = random.randint(1, 28)
        
        for i in range(months, 0, -1):
            # 결제 시작일 (과거부터)
            pay_start = base_date - timedelta(days=30 * i)
            pay_start = pay_start.replace(day=billing_day)
            
            # 다음 결제일
            pay_next = pay_start + timedelta(days=30)
            
            # 구독 타입 랜덤 선택
            price_types = ["basic", "standard", "premium"]
            price_type = random.choice(price_types)
            
            # 가격 조정 (타입별)
            base_price = service_info["price"]
            if price_type == "basic":
                price = int(base_price * 0.8)
            elif price_type == "standard":
                price = base_price
            else:  # premium
                price = int(base_price * 1.2)
            
            # 구독 타입명
            price_names = {
                "basic": "베이직",
                "standard": "스탠다드", 
                "premium": "프리미엄"
            }
            
            # 결제 주기 (대부분 월간, 일부 연간)
            billing_type = "monthly" if random.random() > 0.1 else "yearly"
            billing_name = "월간구독" if billing_type == "monthly" else "연간구독"
            
            # 연간 구독인 경우 가격 조정
            if billing_type == "yearly":
                price = int(price * 12 * 0.8)  # 20% 할인
            
            pay_list.append({
                "id": str(i),
                "pay_start": pay_start.strftime("%Y-%m-%d"),
                "pay_next": pay_next.strftime("%Y-%m-%d"),
                "price_type": price_type,
                "price_name": price_names[price_type],
                "billing_type": billing_type,
                "billing_name": billing_name,
                "price": str(price),
                "currency": "KRW",
                "company": bank_mapping.get(bank_code.lower(), bank_code.upper())
            })
        
        return pay_list
    
    # 결과 데이터 구조
    result = {"sub_category": {}}
    
    # 각 카테고리별로 서비스 생성
    for category, services in filtered_services.items():
        result["sub_category"][category] = []
        
        # 각 서비스별로 데이터 생성
        for service_name, service_info in services.items():
            # 입력받은 은행 리스트에서만 랜덤 선택
            if company:
                selected_bank = random.choice(company)
            else:
                # 은행이 지정되지 않은 경우 기본값 사용
                selected_bank = "kb"
            
            # 결제 내역 생성
            pay_list = generate_pay_list(service_name, service_info, selected_bank, months)
            
            # 서비스 데이터 추가
            service_data = {
                service_name: {
                    "icon": service_info["icon"],
                    "pay_list": pay_list
                }
            }
            
            result["sub_category"][category].append(service_data)

    return result
