from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from ..database.connection import get_db
from ..auth_service import AuthService
from ..schemas.auth import UserCreate, UserResponse, UserLogin, Token, UserUpdate, PasswordChange
from ..auth_utils import get_current_user, get_current_user_id
from ..schemas.auth import TokenData

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """새 사용자 회원가입"""
    try:
        auth_service = AuthService(db)
        user = auth_service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        import traceback
        print(f"회원가입 오류: {e}")
        print(f"오류 상세: {traceback.format_exc()}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"회원가입 중 오류가 발생했습니다: {str(e)}")


@router.post("/login", response_model=Token)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """사용자 로그인"""
    try:
        auth_service = AuthService(db)
        token = auth_service.login_user(user_data)
        return token
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="로그인 중 오류가 발생했습니다.")


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: TokenData = Depends(get_current_user), db: Session = Depends(get_db)):
    """현재 로그인한 사용자 정보 조회"""
    auth_service = AuthService(db)
    user = auth_service.get_user_by_id(current_user.user_id)
    
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="사용자를 찾을 수 없습니다.")
    
    return user


@router.put("/me", response_model=UserResponse)
def update_current_user(
    user_data: UserUpdate,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """현재 사용자 정보 업데이트"""
    try:
        auth_service = AuthService(db)
        user = auth_service.update_user(current_user.user_id, user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="사용자 정보 업데이트 중 오류가 발생했습니다.")


@router.post("/change-password")
def change_password(
    password_data: PasswordChange,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """비밀번호 변경"""
    try:
        auth_service = AuthService(db)
        success = auth_service.change_password(
            current_user.user_id,
            password_data.current_password,
            password_data.new_password
        )
        
        if success:
            return {"message": "비밀번호가 성공적으로 변경되었습니다."}
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="비밀번호 변경에 실패했습니다.")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="비밀번호 변경 중 오류가 발생했습니다.")


@router.delete("/me")
def deactivate_current_user(current_user: TokenData = Depends(get_current_user), db: Session = Depends(get_db)):
    """현재 사용자 계정 비활성화"""
    try:
        auth_service = AuthService(db)
        success = auth_service.deactivate_user(current_user.user_id)
        
        if success:
            return {"message": "계정이 비활성화되었습니다."}
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="계정 비활성화에 실패했습니다.")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="계정 비활성화 중 오류가 발생했습니다.")


@router.post("/verify-email")
def verify_email(current_user: TokenData = Depends(get_current_user), db: Session = Depends(get_db)):
    """이메일 인증 (테스트용 - 실제로는 이메일 링크를 통한 인증 필요)"""
    try:
        auth_service = AuthService(db)
        success = auth_service.verify_user_email(current_user.user_id)
        
        if success:
            return {"message": "이메일이 인증되었습니다."}
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="이메일 인증에 실패했습니다.")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="이메일 인증 중 오류가 발생했습니다.")


@router.get("/health")
def auth_health():
    """인증 서비스 상태 확인"""
    return {"status": "healthy", "service": "authentication"}
