#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import random
from urllib.parse import urlparse

class ExternalCardAPIClient:
    """외부 카드사 API 클라이언트 - 목업 데이터 제공"""
    
    def __init__(self):
        self.supported_card_companies = {
            "KB": "KB국민카드",
            "Shinhan": "신한카드", 
            "Hyundai": "현대카드",
            "Samsung": "삼성카드",
            "Lotte": "롯데카드",
            "BC": "BC카드",
            "NH": "NH농협카드",
            "Hana": "하나카드"
        }
        
        # 카드사별 목업 데이터 템플릿
        self.mock_data_templates = {
            "KB": self._get_kb_mock_data,
            "Shinhan": self._get_shinhan_mock_data,
            "Hyundai": self._get_hyundai_mock_data,
            "Samsung": self._get_samsung_mock_data,
            "Lotte": self._get_lotte_mock_data,
            "BC": self._get_bc_mock_data,
            "NH": self._get_nh_mock_data,
            "Hana": self._get_hana_mock_data
        }
    
    def fetch_card_transactions(self, api_url: str, user_id: str, card_company: str = None) -> Dict[str, Any]:
        """
        외부 카드사 API에서 거래내역 조회
        
        Args:
            api_url: 외부 API URL
            user_id: 사용자 ID
            card_company: 카드사 (URL에서 자동 감지하거나 명시)
            
        Returns:
            실제 은행 API 응답 형태의 거래내역
        """
        try:
            # URL에서 카드사 감지
            if not card_company:
                card_company = self._detect_card_company_from_url(api_url)
            
            if not card_company or card_company not in self.supported_card_companies:
                card_company = random.choice(list(self.supported_card_companies.keys()))
            
            # 목업 데이터 생성
            mock_data = self.mock_data_templates[card_company](user_id)
            
            return mock_data
            
        except Exception as e:
            raise Exception(f"카드 거래내역 조회 실패: {str(e)}")
    
    def _detect_card_company_from_url(self, api_url: str) -> Optional[str]:
        """URL에서 카드사 감지"""
        url_lower = api_url.lower()
        
        # URL 패턴 매칭
        if "kb" in url_lower or "국민" in url_lower:
            return "KB"
        elif "shinhan" in url_lower or "신한" in url_lower:
            return "Shinhan"
        elif "hyundai" in url_lower or "현대" in url_lower:
            return "Hyundai"
        elif "samsung" in url_lower or "삼성" in url_lower:
            return "Samsung"
        elif "lotte" in url_lower or "롯데" in url_lower:
            return "Lotte"
        elif "bc" in url_lower:
            return "BC"
        elif "nh" in url_lower or "농협" in url_lower:
            return "NH"
        elif "hana" in url_lower or "하나" in url_lower:
            return "Hana"
        
        return None
    
    def _get_kb_mock_data(self, user_id: str) -> Dict[str, Any]:
        """KB국민카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "KB", 25)
    
    def _get_shinhan_mock_data(self, user_id: str) -> Dict[str, Any]:
        """신한카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "Shinhan", 20)
    
    def _get_hyundai_mock_data(self, user_id: str) -> Dict[str, Any]:
        """현대카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "Hyundai", 18)
    
    def _get_samsung_mock_data(self, user_id: str) -> Dict[str, Any]:
        """삼성카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "Samsung", 22)
    
    def _get_lotte_mock_data(self, user_id: str) -> Dict[str, Any]:
        """롯데카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "Lotte", 19)
    
    def _get_bc_mock_data(self, user_id: str) -> Dict[str, Any]:
        """BC카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "BC", 21)
    
    def _get_nh_mock_data(self, user_id: str) -> Dict[str, Any]:
        """NH농협카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "NH", 17)
    
    def _get_hana_mock_data(self, user_id: str) -> Dict[str, Any]:
        """하나카드 목업 데이터 - 실제 은행 API 응답 형태"""
        return self._generate_bank_api_response(user_id, "Hana", 16)
    
    def _generate_bank_api_response(self, user_id: str, card_company: str, record_count: int) -> Dict[str, Any]:
        """실제 은행 API 응답 형태로 거래내역 생성"""
        now = datetime.utcnow()
        
        # 100개의 현실적인 거래처 목록
        merchants = [
            # 구독 서비스 (15개)
            ("Netflix", 13500), ("Spotify", 11000), ("YouTube Premium", 10461),
            ("Disney+", 9900), ("Tving", 13900), ("Wavve", 13900),
            ("Apple Music", 5500), ("Melon", 8900), ("Genie", 8900),
            ("ChatGPT Plus", 22000), ("Notion", 8000), ("Figma", 12000),
            ("Adobe Creative Cloud", 22000), ("Microsoft 365", 11675),
            ("Google Workspace", 4900),
            
            # 커피/음료 (10개)
            ("스타벅스 강남점", 6500), ("스타벅스 홍대점", 5800), ("투썸플레이스", 5500),
            ("할리스커피", 4800), ("이디야커피", 3500), ("메가MGC커피", 3000),
            ("컴포즈커피", 2800), ("빽다방", 2500), ("스타벅스 명동점", 7200),
            ("스타벅스 신촌점", 6100),
            
            # 편의점/마트 (15개)
            ("CU편의점", 3500), ("GS25", 2800), ("세븐일레븐", 4200),
            ("올리브영", 15000), ("올리브영", 8500), ("올리브영", 22000),
            ("이마트", 45000), ("이마트", 32000), ("이마트", 18000),
            ("홈플러스", 38000), ("홈플러스", 25000), ("홈플러스", 42000),
            ("롯데마트", 29000), ("롯데마트", 15000), ("롯데마트", 35000),
            
            # 온라인 쇼핑 (15개)
            ("쿠팡", 25000), ("쿠팡", 15000), ("쿠팡", 35000),
            ("쿠팡", 12000), ("쿠팡", 28000), ("네이버", 5000),
            ("네이버", 12000), ("네이버", 8000), ("카카오", 15000),
            ("카카오", 8000), ("카카오", 22000), ("11번가", 25000),
            ("11번가", 18000), ("G마켓", 22000), ("SSG.COM", 30000),
            
            # 배달/음식 (10개)
            ("배달의민족", 18000), ("배달의민족", 12000), ("배달의민족", 25000),
            ("요기요", 15000), ("요기요", 9000), ("요기요", 20000),
            ("쿠팡이츠", 16000), ("쿠팡이츠", 11000), ("쿠팡이츠", 23000),
            ("배달의민족", 16000),
            
            # 교통 (8개)
            ("지하철", 1350), ("지하철", 1350), ("지하철", 1350),
            ("버스", 1200), ("버스", 1200), ("택시", 8500),
            ("카카오T", 8000), ("우버", 15000),
            
            # 여행/숙박 (8개)
            ("네이버예약", 45000), ("야놀자", 120000), ("여기어때", 110000),
            ("아고다", 95000), ("한화리조트", 120000), ("롯데월드", 55000),
            ("에버랜드", 48000), ("CGV", 14000),
            
            # 패션/뷰티 (8개)
            ("올리브네트웍스", 18000), ("이니스프리", 12000), ("네이처리퍼블릭", 8500),
            ("아리따움", 9500), ("스파오", 15000), ("유니클로", 25000),
            ("ZARA", 45000), ("무신사", 28000),
            
            # 패스트푸드 (6개)
            ("맥도날드", 8500), ("버거킹", 7500), ("KFC", 8000),
            ("롯데리아", 6500), ("서브웨이", 12000), ("도미노피자", 25000),
            
            # 도서/문화 (5개)
            ("교보문고", 25000), ("영풍문고", 22000), ("반디앤루니스", 20000),
            ("예스24", 18000), ("인터파크", 35000)
        ]
        
        # 거래내역 생성
        res_list = []
        balance_amt = 1000000  # 초기 잔액
        
        for i in range(record_count):
            merchant, base_amount = random.choice(merchants)
            
            # 거래일시 생성 (최근 60일 내)
            tran_date = now - timedelta(days=random.randint(1, 60))
            tran_date_str = tran_date.strftime("%Y%m%d")
            tran_time = f"{random.randint(0, 23):02d}{random.randint(0, 59):02d}{random.randint(0, 59):02d}"
            
            # 거래금액 (기본 금액에 약간의 변동)
            tran_amt = base_amount + random.randint(-1000, 1000)
            if tran_amt < 0:
                tran_amt = abs(tran_amt)
            
            # 입출금 타입 (카드 거래는 모두 출금)
            inout_type = "출금"
            tran_type = "카드"
            
            # 잔액 계산
            balance_amt -= tran_amt
            
            transaction = {
                "tran_date": tran_date_str,
                "tran_time": tran_time,
                "inout_type": inout_type,
                "tran_type": tran_type,
                "printed_content": merchant,
                "tran_amt": str(tran_amt),
                "after_balance_amt": str(balance_amt),
                "branch_name": f"{card_company}카드"
            }
            
            res_list.append(transaction)
        
        # 날짜순 정렬 (최신순)
        res_list.sort(key=lambda x: (x["tran_date"], x["tran_time"]), reverse=True)
        
        # API 응답 형태로 구성
        api_response = {
            "api_tran_id": f"{user_id}_{card_company}_{now.strftime('%Y%m%d%H%M%S')}",
            "api_tran_dtm": now.strftime("%Y%m%d%H%M%S%f")[:17],
            "rsp_code": "A0000",
            "rsp_message": "",
            "bank_tran_id": f"F{user_id}{card_company}{now.strftime('%Y%m%d%H%M%S')}",
            "bank_tran_date": now.strftime("%Y%m%d"),
            "bank_code_tran": "097",
            "bank_rsp_code": "000",
            "bank_rsp_message": "",
            "bank_name": f"{self.supported_card_companies[card_company]}",
            "fintech_use_num": f"{user_id}{card_company}{now.strftime('%Y%m%d')}",
            "balance_amt": str(balance_amt),
            "page_record_cnt": str(record_count),
            "next_page_yn": "N",
            "befor_inquiry_trace_info": f"1T{now.strftime('%Y%m%d%H')}",
            "res_list": res_list
        }
        
        return api_response
    
    def get_supported_card_companies(self) -> Dict[str, str]:
        """지원하는 카드사 목록 반환"""
        return self.supported_card_companies.copy()
    
    def test_card_connection(self, api_url: str, card_company: str = None) -> Dict[str, Any]:
        """카드사 연결 테스트"""
        try:
            card_company = card_company or self._detect_card_company_from_url(api_url)
            
            if not card_company:
                return {
                    "success": False,
                    "message": "지원하지 않는 카드사입니다.",
                    "supported_companies": list(self.supported_card_companies.keys())
                }
            
            # 테스트용 거래내역 1건 생성
            test_data = self._generate_bank_api_response("test_user", card_company, 1)
            
            return {
                "success": True,
                "message": f"{self.supported_card_companies[card_company]} 연결 성공",
                "card_company": card_company,
                "card_company_name": self.supported_card_companies[card_company],
                "test_transaction": test_data["res_list"][0] if test_data["res_list"] else None
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"연결 테스트 실패: {str(e)}"
            }
