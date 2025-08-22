from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
from .database.connection import UserDB
from .schemas.auth import UserCreate, UserResponse, UserLogin, Token, UserUpdate
from .auth_utils import get_password_hash, verify_password, create_access_token, generate_user_id


class AuthService:
    """사용자 인증 서비스"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, user_data: UserCreate) -> UserResponse:
        """새 사용자 생성"""
        # 이메일 중복 체크
        existing_user = self.db.query(UserDB).filter(UserDB.email == user_data.email).first()
        if existing_user:
            raise ValueError("이미 등록된 이메일입니다.")
        
        # 사용자 ID 생성
        user_id = generate_user_id()
        
        # 비밀번호 해싱
        hashed_password = get_password_hash(user_data.password)
        
        # 사용자 생성
        db_user = UserDB(
            id=user_id,
            email=user_data.email,
            name=user_data.name,
            hashed_password=hashed_password,
            is_active=True,
            is_verified=False
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return UserResponse(
            id=db_user.id,
            email=db_user.email,
            name=db_user.name,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at
        )
    
    def authenticate_user(self, email: str, password: str) -> Optional[UserDB]:
        """사용자 인증"""
        user = self.db.query(UserDB).filter(UserDB.email == email).first()
        
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        return user
    
    def login_user(self, user_data: UserLogin) -> Token:
        """사용자 로그인"""
        user = self.authenticate_user(user_data.email, user_data.password)
        
        if not user:
            raise ValueError("이메일 또는 비밀번호가 올바르지 않습니다.")
        
        # 액세스 토큰 생성
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user.id, "email": user.email},
            expires_delta=access_token_expires
        )
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=30 * 60,  # 30분
            user=UserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        )
    
    def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """사용자 ID로 사용자 정보 조회"""
        user = self.db.query(UserDB).filter(UserDB.id == user_id).first()
        
        if not user:
            return None
        
        return UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    
    def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        """이메일로 사용자 정보 조회"""
        user = self.db.query(UserDB).filter(UserDB.email == email).first()
        
        if not user:
            return None
        
        return UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    
    def update_user(self, user_id: str, user_data: UserUpdate) -> UserResponse:
        """사용자 정보 업데이트"""
        user = self.db.query(UserDB).filter(UserDB.id == user_id).first()
        
        if not user:
            raise ValueError("사용자를 찾을 수 없습니다.")
        
        # 업데이트할 필드만 수정
        if user_data.name is not None:
            user.name = user_data.name
        
        if user_data.email is not None:
            # 이메일 중복 체크 (자신 제외)
            existing_user = self.db.query(UserDB).filter(
                and_(UserDB.email == user_data.email, UserDB.id != user_id)
            ).first()
            if existing_user:
                raise ValueError("이미 사용 중인 이메일입니다.")
            user.email = user_data.email
        
        user.updated_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(user)
        
        return UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    
    def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        """비밀번호 변경"""
        user = self.db.query(UserDB).filter(UserDB.id == user_id).first()
        
        if not user:
            raise ValueError("사용자를 찾을 수 없습니다.")
        
        # 현재 비밀번호 확인
        if not verify_password(current_password, user.hashed_password):
            raise ValueError("현재 비밀번호가 올바르지 않습니다.")
        
        # 새 비밀번호 해싱
        user.hashed_password = get_password_hash(new_password)
        user.updated_at = datetime.now()
        
        self.db.commit()
        return True
    
    def deactivate_user(self, user_id: str) -> bool:
        """사용자 비활성화"""
        user = self.db.query(UserDB).filter(UserDB.id == user_id).first()
        
        if not user:
            return False
        
        user.is_active = False
        user.updated_at = datetime.now()
        
        self.db.commit()
        return True
    
    def verify_user_email(self, user_id: str) -> bool:
        """사용자 이메일 인증"""
        user = self.db.query(UserDB).filter(UserDB.id == user_id).first()
        
        if not user:
            return False
        
        user.is_verified = True
        user.updated_at = datetime.now()
        
        self.db.commit()
        return True
