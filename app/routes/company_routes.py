from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
from ..llm.bedrock_agent import get_bedrock_client
from ..auth_utils import get_current_user
from ..schemas.auth import TokenData
from .mock_data_generator import generate_mock_subscription_data

logger = logging.getLogger(__name__)

router = APIRouter()

class CompanyCheckRequest(BaseModel):
    """회사 정보 확인 요청 모델"""
    company_name: str
    include_analysis: bool = True

class CompanyCheckResponse(BaseModel):
    """회사 정보 확인 응답 모델"""
    success: bool
    company_name: str
    company_info: Optional[Dict[str, Any]] = None
    analysis: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

@router.post("/check_company", response_model=CompanyCheckResponse)
async def check_company(
    request: CompanyCheckRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    회사 정보 확인 및 분석
    
    Bedrock Agent를 사용하여 회사의 구독 서비스 여부와 관련 정보를 분석합니다.
    """
    try:
        logger.info(f"회사 정보 확인 요청: {request.company_name} (사용자: {current_user.email})")
        
        # Bedrock Agent 클라이언트 가져오기
        try:
            bedrock_client = get_bedrock_client()
        except ValueError as e:
            logger.error(f"Bedrock Agent 클라이언트 초기화 실패: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="Bedrock Agent 설정이 완료되지 않았습니다. BEDROCK_AGENT_ID 환경변수를 확인해주세요."
            )
        
        # 회사 정보 확인
        result = bedrock_client.check_company_info(request.company_name)
        
        if not result['success']:
            logger.error(f"Bedrock Agent 호출 실패: {result.get('error_message', 'Unknown error')}")
            raise HTTPException(
                status_code=500,
                detail=f"회사 정보 분석 중 오류가 발생했습니다: {result.get('error_message', 'Unknown error')}"
            )
        
        # 응답 구성
        response_data = {
            'success': True,
            'company_name': request.company_name,
            'company_info': result.get('parsed_data', {}),
            'analysis': result.get('parsed_data', {}) if request.include_analysis else None
        }
        
        logger.info(f"회사 정보 확인 완료: {request.company_name}")
        return CompanyCheckResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"회사 정보 확인 중 예외 발생: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"회사 정보 확인 중 오류가 발생했습니다: {str(e)}"
        )

@router.get("/check_company/{company_name}")
async def check_company_get(
    company_name: str,
    include_analysis: bool = Query(True, description="분석 결과 포함 여부"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    GET 방식으로 회사 정보 확인
    
    URL 경로에 회사명을 포함하여 회사 정보를 확인합니다.
    """
    request = CompanyCheckRequest(
        company_name=company_name,
        include_analysis=include_analysis
    )
    
    return await check_company(request, current_user)

@router.get("/bedrock-agent/info")
async def get_bedrock_agent_info(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Bedrock Agent 정보 조회
    
    현재 설정된 Bedrock Agent의 정보를 반환합니다.
    """
    try:
        logger.info(f"Bedrock Agent 정보 조회 요청 (사용자: {current_user.email})")
        
        # Bedrock Agent 클라이언트 가져오기
        try:
            bedrock_client = get_bedrock_client()
        except ValueError as e:
            logger.error(f"Bedrock Agent 클라이언트 초기화 실패: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="Bedrock Agent 설정이 완료되지 않았습니다. BEDROCK_AGENT_ID 환경변수를 확인해주세요."
            )
        
        # Agent 정보 조회
        agent_info = bedrock_client.get_agent_info()
        
        if agent_info is None:
            raise HTTPException(
                status_code=500,
                detail="Bedrock Agent 정보를 가져올 수 없습니다."
            )
        
        logger.info(f"Bedrock Agent 정보 조회 완료: {agent_info['agent_name']}")
        return {
            'success': True,
            'agent_info': agent_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bedrock Agent 정보 조회 중 예외 발생: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Bedrock Agent 정보 조회 중 오류가 발생했습니다: {str(e)}"
        )



@router.post("/mock-test")
async def mock_test(
    company: list[str] = Query(..., description="은행 코드 리스트"),
    id: str = Query("", description="사용자 email ID"),
):
    """
    모의 구독 데이터 테스트 엔드포인트
    
    호출할 때마다 새로운 랜덤 데이터를 반환합니다.
    """
    try:
        logger.info(f"모의 데이터 생성 요청 (사용자: {id}, 은행들: {company})")
        
        # 새로운 랜덤 데이터 생성
        mock_data = generate_mock_subscription_data(company, id)
        
        logger.info(f"새로운 랜덤 데이터 생성 완료")
        return mock_data
        
    except Exception as e:
        logger.error(f"모의 데이터 생성 중 예외 발생: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"모의 데이터 생성 중 오류가 발생했습니다: {str(e)}"
        )




@router.post("/sync-transactions")
async def sync_transactions(
    company: list[str] = Query(..., description="은행 코드 리스트"),
    id: str = Query("", description="사용자 email ID"),
):
    """
    거래내역 동기화 및 분석
    
    지원하는 은행: KB, SA, HY, NH, KA
    Bedrock Agent를 사용하여 람다 함수를 통해 은행 API를 호출하고 거래내역을 동기화합니다.
    """
    try:
        logger.info(f"거래내역 동기화 요청 (사용자: {id}, 은행들: {company})")
        
        # 지원하는 은행 목록 확인
        supported_banks = ["kb", "sa", "hy", "nh", "ka"]
        invalid_banks = [bank for bank in company if bank.lower() not in [b.lower() for b in supported_banks]]
        
        if invalid_banks:
            raise HTTPException(
                status_code=400,
                detail=f"지원하지 않는 은행입니다: {', '.join(invalid_banks)}. 지원하는 은행: {', '.join(supported_banks)}"
            )
        
        # Bedrock Agent 클라이언트 가져오기
        try:
            bedrock_client = get_bedrock_client()
        except ValueError as e:
            logger.error(f"Bedrock Agent 클라이언트 초기화 실패: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="Bedrock Agent 설정이 완료되지 않았습니다. BEDROCK_AGENT_ID 환경변수를 확인해주세요."
            )
        
        # 거래내역 동기화 및 분석
        result = bedrock_client.sync_transactions({"banks": [bank.upper() for bank in company], "user_id": id})
        
        if not result['success']:
            logger.error(f"거래내역 동기화 실패: {result.get('error_message', 'Unknown error')}")
            raise HTTPException(
                status_code=500,
                detail=f"거래내역 동기화 중 오류가 발생했습니다: {result.get('error_message', 'Unknown error')}"
            )
        
        logger.info(f"거래내역 동기화 완료")
        return {
            'success': True,
            'sync_result': result.get('parsed_data', {}),
            'bank_data': result.get('bank_data', {}),
            'user_id': result.get('user_id', id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"거래내역 동기화 중 예외 발생: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"거래내역 동기화 중 오류가 발생했습니다: {str(e)}"
        )
