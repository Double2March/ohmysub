from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    """사용자 생성 요청"""
    email: EmailStr = Field(..., description="사용자 이메일")
    password: str = Field(..., min_length=8, description="비밀번호 (최소 8자)")
    name: str = Field(..., min_length=2, description="사용자 이름")


class UserLogin(BaseModel):
    """사용자 로그인 요청"""
    email: EmailStr = Field(..., description="사용자 이메일")
    password: str = Field(..., description="비밀번호")


class User(BaseModel):
    """사용자 모델"""
    id: str
    email: str
    name: str
    created_at: datetime
    updated_at: datetime


class UserResponse(BaseModel):
    """사용자 정보 응답"""
    id: str
    email: str
    name: str
    created_at: datetime
    updated_at: datetime


class Token(BaseModel):
    """인증 토큰 응답"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class TokenData(BaseModel):
    """토큰 데이터"""
    user_id: Optional[str] = None
    email: Optional[str] = None


class PasswordChange(BaseModel):
    """비밀번호 변경 요청"""
    current_password: str = Field(..., description="현재 비밀번호")
    new_password: str = Field(..., min_length=8, description="새 비밀번호")


class UserUpdate(BaseModel):
    """사용자 정보 업데이트"""
    name: Optional[str] = Field(None, min_length=2, description="사용자 이름")
    email: Optional[EmailStr] = Field(None, description="사용자 이메일")
