import json
import logging
from typing import Dict, Any, Optional

try:
    import boto3
    from botocore.exceptions import ClientError, NoCredentialsError
except ImportError:
    boto3 = None
    ClientError = Exception
    NoCredentialsError = Exception

logger = logging.getLogger(__name__)

class BedrockAgentClient:
    """AWS Bedrock Agent 클라이언트"""
    
    def __init__(self, agent_id: str, region: str = "us-east-1"):
        """
        Bedrock Agent 클라이언트 초기화
        
        Args:
            agent_id: Bedrock Agent ID
            region: AWS 리전 (기본값: us-east-1)
        """
        self.agent_id = agent_id
        self.region = region

        if boto3 is None:
            raise ValueError("boto3가 설치되지 않았습니다. pip install boto3를 실행해주세요.")

        try:
            # Bedrock Agent Runtime 클라이언트 생성
            self.bedrock_agent_runtime = boto3.client(
                'bedrock-agent-runtime',
                region_name=region
            )
            
            # Bedrock Agent 클라이언트 생성 (Agent 정보 조회용)
            self.bedrock_agent = boto3.client(
                'bedrock-agent',
                region_name=region
            )
            
            logger.info(f"Bedrock Agent 클라이언트 초기화 완료 (Agent ID: {agent_id})")
            
        except NoCredentialsError:
            logger.error("AWS 자격 증명을 찾을 수 없습니다.")
            raise
        except Exception as e:
            logger.error(f"Bedrock Agent 클라이언트 초기화 실패: {str(e)}")
            raise
    
    def get_agent_info(self) -> Optional[Dict[str, Any]]:
        """
        Agent 정보 조회
        
        Returns:
            Agent 정보 딕셔너리 또는 None
        """
        try:
            response = self.bedrock_agent.get_agent(
                agentId=self.agent_id
            )
            
            agent_info = {
                'agent_id': response['agent']['agentId'],
                'agent_name': response['agent']['agentName'],
                'description': response['agent'].get('description', ''),
                'status': response['agent']['agentStatus'],
                'created_at': response['agent']['createdAt'].isoformat(),
                'updated_at': response['agent']['updatedAt'].isoformat()
            }
            
            logger.info(f"Agent 정보 조회 성공: {agent_info['agent_name']}")
            return agent_info
            
        except ClientError as e:
            logger.error(f"Agent 정보 조회 실패: {e}")
            return None
        except Exception as e:
            logger.error(f"Agent 정보 조회 중 예외 발생: {str(e)}")
            return None
    
    def invoke_agent(self, 
                    input_text: str, 
                    session_id: Optional[str] = None,
                    enable_trace: bool = False) -> Dict[str, Any]:
        """
        Bedrock Agent 호출
        
        Args:
            input_text: 사용자 입력 텍스트
            session_id: 세션 ID (선택사항)
            enable_trace: 추적 활성화 여부
            
        Returns:
            Agent 응답 딕셔너리
        """
        try:
            # 요청 페이로드 구성
            request_body = {
                'input': {
                    'text': input_text
                }
            }
            
            # 세션 ID가 제공된 경우 추가
            if session_id:
                request_body['sessionId'] = session_id
            
            # 추적 활성화 여부 설정
            if enable_trace:
                request_body['enableTrace'] = True
            
            logger.info(f"Agent 호출 시작: {input_text[:100]}...")
            
            # Agent 호출
            response = self.bedrock_agent_runtime.invoke_agent(
                agentId=self.agent_id,
                input=request_body['input'],
                sessionId=request_body.get('sessionId'),
                enableTrace=request_body.get('enableTrace', False)
            )
            
            # 응답 처리
            response_body = response['completion']
            
            # 응답 스트림 읽기
            response_text = ""
            for event in response_body:
                chunk = event.get('chunk', {})
                if 'bytes' in chunk:
                    chunk_text = chunk['bytes'].decode('utf-8')
                    response_text += chunk_text
            
            result = {
                'success': True,
                'response_text': response_text,
                'session_id': response.get('sessionId'),
                'input_text': input_text,
                'agent_id': self.agent_id
            }
            
            logger.info(f"Agent 호출 성공: 응답 길이 {len(response_text)} 문자")
            return result
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Agent 호출 실패 ({error_code}): {error_message}")
            
            return {
                'success': False,
                'error_code': error_code,
                'error_message': error_message,
                'input_text': input_text,
                'agent_id': self.agent_id
            }
            
        except Exception as e:
            logger.error(f"Agent 호출 중 예외 발생: {str(e)}")
            
            return {
                'success': False,
                'error_code': 'UNKNOWN_ERROR',
                'error_message': str(e),
                'input_text': input_text,
                'agent_id': self.agent_id
            }
    
    def check_company_info(self, company_name: str) -> Dict[str, Any]:
        """
        회사 정보 확인 (구독 서비스 분석용)
        
        Args:
            company_name: 확인할 회사명
            
        Returns:
            회사 정보 분석 결과
        """
        prompt = f"""
        다음 회사에 대한 정보를 분석해주세요:
        
        회사명: {company_name}
        
        다음 정보를 포함해서 응답해주세요:
        1. 회사 유형 (구독 서비스, 일회성 서비스, 기타)
        2. 주요 서비스/제품
        3. 일반적인 월 구독료 범위
        4. 서비스 카테고리 (엔터테인먼트, 생산성, 보안, 기타)
        5. 신뢰도 평가 (높음/보통/낮음)
        6. 추가 정보나 주의사항
        
        JSON 형식으로 응답해주세요.
        """
        
        result = self.invoke_agent(prompt)
        
        if result['success']:
            try:
                # JSON 응답 파싱 시도
                import re
                json_match = re.search(r'\{.*\}', result['response_text'], re.DOTALL)
                if json_match:
                    parsed_data = json.loads(json_match.group())
                    result['parsed_data'] = parsed_data
                else:
                    # JSON이 아닌 경우 텍스트로 처리
                    result['parsed_data'] = {
                        'company_name': company_name,
                        'analysis': result['response_text']
                    }
            except json.JSONDecodeError:
                # JSON 파싱 실패 시 텍스트로 처리
                result['parsed_data'] = {
                    'company_name': company_name,
                    'analysis': result['response_text']
                }
        
        return result
    
    def sync_transactions(self, bank_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        거래내역 동기화 및 분석 (구독 패턴 감지)
        
        Args:
            bank_data: 은행 정보 딕셔너리 (banks 리스트와 user_id 포함)
            
        Returns:
            거래내역 동기화 및 분석 결과
        """
        banks = bank_data.get('banks', [])
        user_id = bank_data.get('user_id', '')
        bank_names = ', '.join(banks)
        
                                          # 거래내역 동기화 프롬프트 (람다 함수 호출 포함)
        sync_text = f"""
        다음 은행들의 거래내역을 동기화하고 구독 서비스를 분석해주세요: {bank_names}
        
        다음 작업을 순서대로 수행해주세요:
        
        1. 람다 함수를 사용하여 각 은행의 카드 거래 데이터를 생성합니다:
           - 함수명: card-transaction-generator
           - 입력 파라미터: {{"companies": {banks}, "user_id": "{user_id}", "months": 3}}
           - 각 은행별로 최근 3개월간의 카드 거래 데이터를 생성합니다
           - 구독 서비스와 일반 거래가 모두 포함됩니다
           - 구독 서비스는 2개월 이상 1달 간격으로 동일한 날짜에 동일한 가격으로 정기 결제됩니다
        
        2. 생성된 거래내역을 분석하여 구독 서비스를 식별합니다:
           - 정기적으로 발생하는 거래 패턴을 찾습니다 (2개월 이상 반복, 동일한 금액)
           - 구독 서비스로 분류할 수 있는 항목들을 식별합니다
           - 다음 구독 서비스 카테고리와 구독 타입을 확인하세요:
             * music: spotify (11,000/14,000/17,000), genie (8,900/11,900/14,900), melon (7,900/10,900/13,900)
             * ott: netflix (9,900/13,900/17,000), wavve (8,900/12,900/16,000), tving (7,900/11,900/15,000)
             * shopping: baemin (4,900), yogiyo (3,900), coupang (2,900) - 모두 standard만
             * streaming: youtubePremium (10,461/13,461/16,461), spotv (12,000/15,000/18,000)
             * tools: claude (15,000/22,000/30,000), openai (16,000/23,000/31,000), gemini (17,000/24,000/32,000)
        
        3. 각 구독 서비스의 정보를 정리합니다:
           - 서비스명
           - 월 구독료
           - 카테고리 (music, ott, shopping, streaming, tools)
           - 구독 타입 (basic, standard, premium)
           - 구독 타입명 (베이직, 스탠다드, 프리미엄)
           - 다음 결제일 (마지막 결제일 + 1개월)
           - 신뢰도 (높음/보통/낮음)
           - 은행별 구분
           - 결제 주기 (monthly/yearly)
        
        4. 결과를 JSON 형식으로 정리합니다:
        {{
            "sync_status": "success",
            "total_subscriptions": 숫자,
            "banks_processed": {banks},
            "subscriptions": [
                {{
                    "service_name": "서비스명",
                    "monthly_fee": 금액,
                    "category": "카테고리",
                    "price_type": "basic/standard/premium",
                    "price_name": "베이직/스탠다드/프리미엄",
                    "next_billing_date": "YYYY-MM-DD",
                    "reliability": "높음/보통/낮음",
                    "bank": "은행명",
                    "last_transaction_date": "YYYY-MM-DD",
                    "billing_type": "monthly/yearly"
                }}
            ],
            "summary": {{
                "total_monthly_cost": 총월구독료,
                "category_breakdown": {{
                    "music": 금액,
                    "ott": 금액,
                    "shopping": 금액,
                    "streaming": 금액,
                    "tools": 금액
                }},
                "price_type_breakdown": {{
                    "basic": 금액,
                    "standard": 금액,
                    "premium": 금액
                }}
            }}
        }}
        
        람다 함수를 통해 카드 거래 데이터를 생성한 후 분석해주세요.
        """
        
        result = self.invoke_agent(sync_text)
        
        if result['success']:
            # 동기화 결과에 은행 데이터 추가
            result['bank_data'] = bank_data
            result['user_id'] = user_id
            
            try:
                # JSON 응답 파싱 시도
                import re
                json_match = re.search(r'\{.*\}', result['response_text'], re.DOTALL)
                if json_match:
                    parsed_data = json.loads(json_match.group())
                    result['parsed_data'] = parsed_data
                else:
                    # JSON이 아닌 경우 텍스트로 처리
                    result['parsed_data'] = {
                        'sync_result': result['response_text'],
                        'banks': banks,
                        'user_id': user_id
                    }
            except json.JSONDecodeError:
                # JSON 파싱 실패 시 텍스트로 처리
                result['parsed_data'] = {
                    'sync_result': result['response_text'],
                    'banks': banks,
                    'user_id': user_id
                }
        
        return result


# 전역 Bedrock Agent 클라이언트 인스턴스
bedrock_client = None

def get_bedrock_client(agent_id: str = None, region: str = "us-east-1") -> BedrockAgentClient:
    """
    Bedrock Agent 클라이언트 싱글톤 인스턴스 반환
    
    Args:
        agent_id: Agent ID (환경변수에서 가져오거나 직접 지정)
        region: AWS 리전
        
    Returns:
        BedrockAgentClient 인스턴스
    """
    global bedrock_client
    
    if bedrock_client is None:
        # 환경변수에서 Agent ID 가져오기
        if agent_id is None:
            import os
            agent_id = os.getenv('BEDROCK_AGENT_ID')
            
            if not agent_id:
                raise ValueError("BEDROCK_AGENT_ID 환경변수가 설정되지 않았습니다.")
        
        bedrock_client = BedrockAgentClient(agent_id, region)
    
    return bedrock_client

def get_prompt(prompt: str) -> str:
    prompt = f"""
    당신은 구독 서비스 분류 전문가입니다.
    사용자의 카드 결제내역과 구독 서비스 리스트를 비교하여 구독 서비스 데이터를 추출하세요
    사용자의 카드 내역은 3달간 결제내역을 제공합니다.

구독 서비스의 결제 규칙은 다음과 같습니다.
- 동일한 금액의 결제가 2개월 연속으로 발생합니다.
- 마지막 결제일 1달후 결제가 발생합니다. 예를 들어 2025-07-01 결제 후 2025-08-01 결제가 발생합니다.
- 구독 서비스 리스트의 금액과 동일한 금액의 결제가 2달 연속으로 발생합니다.

카드 결제내역 입력 데이터
    api_tran_id - 거래고유번호(API)
    api_tran_dtm - 거래일시(밀리세컨드)
    rsp_code - 응답코드(API)
    rsp_message - 응답메시지(API)
    bank_tran_id - 거래고유번호(참가기관)
    bank_tran_date - 거래일자(참가기관)
    bank_code_tran - 응답코드를 부여한 참가기관.표준(대표)코드
    bank_rsp_code - 응답코드(참가기관)
    bank_rsp_message - 응답메시지(참가기관)
    user_seq_no - 사용자일련번호
    next_page_yn - 다음페이지 존재여부
    befor_inquiry_trace_info - 직전조회추적정보
    bill_cnt - 현재 페이지 조회 건수
    bill_list - 청구목록
        charge_month - 청구년월
        settlement_seq_no - 결제순번
        card_id - 카드 식별자
        charge_amt - 청구금액(-금액가능)
        settlement_day - 결제일
        settlement_date - 결제년월일 (실제 결제일)
        credit_check_type - 신용/체크 구분

예상 출력포멧
[
  {
    "user_id": "user1@test.com",
    "befor_inquiry_trace_info": "trace_netflix_001",
    "service_name": "netflix",
    "service_category": "ott",
    "pay_start": "2025-02-12",
    "pay_next": "2025-03-12",
    "price_type": "standard",
    "price_name": "스탠다드",
    "billing_type": "monthly",
    "billing_name": "월간구독",
    "price": 13900,
    "currency": "KRW",
    "company": "kb",
    "created_at": "2025-01-01T10:30:00Z",
    "updated_at": "2025-01-01T10:30:00Z",
    "is_active": true
  },
  {
    "user_id": "user1@test.com",
    "befor_inquiry_trace_info": "trace_spotify_001",
    "service_name": "spotify",
    "service_category": "music",
    "pay_start": "2025-01-21",
    "pay_next": "2026-01-21",
    "price_type": "premium",
    "price_name": "프리미엄",
    "billing_type": "yearly",
    "billing_name": "연간구독",
    "price": 180000,
    "currency": "KRW",
    "company": "hy",
    "created_at": "2025-01-01T15:45:00Z",
    "updated_at": "2025-01-01T15:45:00Z",
    "is_active": true
  }
]

반드시 JSON 코드블럭(```)을 제외한 문자열로 출력해주세요.
"""

    return prompt