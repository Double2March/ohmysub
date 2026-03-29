from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from .routes.routes import router as api_router
from .routes.auth_routes import router as auth_router
from .routes.notification_routes import router as notification_router
from .routes.dashboard_routes import router as dashboard_router
from .routes.company_routes import router as company_router
import os

app = FastAPI(
    title="OhMySub - 구독 서비스 지능형 관리 플랫폼",
    description="""
    ## 🚀 OhMySub - AI 기반 구독 서비스 관리 플랫폼
    
    오픈뱅킹 API를 통해 수집한 카드/계좌 거래 데이터를 LLM 기반 AI Agent로 분석하여,
    구독 서비스를 자동 식별·관리하는 지능형 금융 데이터 플랫폼입니다.
    
    ### 주요 기능
    - 🔍 **자동 구독 서비스 감지**: AI 기반 거래 패턴 분석
    - 📊 **실시간 분석**: 구독 비용, 카테고리, 신뢰도 분석
    - 💡 **최적화 제안**: 비용 절약 및 중복 서비스 탐지
    - 📈 **대시보드**: 종합적인 구독 현황 및 인사이트
    - 🔐 **사용자 인증**: JWT 기반 보안 인증 시스템
    - 🔔 **스마트 알림**: 구독 갱신 및 비용 경고 알림
    - 📊 **비용 분석**: 상세한 비용 추이 및 카테고리 분석
    
    ### 기술 스택
    - **Backend**: FastAPI + Python
    - **AI Engine**: LLM 기반 구독 패턴 분석
    - **Data**: 오픈뱅킹 API 연동 + SQLite 영구 저장소
    - **Security**: JWT + bcrypt 비밀번호 해싱
    - **Architecture**: MCP 프로토콜 기반 모듈화
    
    ### API 엔드포인트
    - `POST /auth/register`: 사용자 회원가입
    - `POST /auth/login`: 사용자 로그인
    - `POST /api/v1/ingest`: 거래 데이터 수집 및 분석
    - `GET /api/v1/subscriptions`: 구독 서비스 목록
    - `GET /api/v1/notifications`: 알림 목록 조회
    - `POST /api/v1/cost-analysis`: 비용 분석 수행
    - `GET /api/v1/renewal-reminders`: 갱신 알림 확인
    """,
    version="2.1.0",
    contact={
        "name": "OhMySub Team",
        "email": "contact@ohmysub.com"
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# CORS (개발 편의용 전체 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "name": "OhMySub",
        "description": "AI 기반 구독 서비스 지능형 관리 플랫폼",
        "status": "running",
        "version": "2.1.0",
        "links": {
            "health": "/health",
            "docs": "/docs",
            "redoc": "/redoc",
            "auth": "/auth",
            "api": "/api/v1",
            "notifications": "/api/v1/notifications"
        },
        "features": [
            "자동 구독 서비스 감지",
            "AI 기반 거래 패턴 분석",
            "실시간 비용 분석",
            "최적화 제안",
            "종합 대시보드",
            "사용자 인증 시스템",
            "영구 데이터 저장소",
            "스마트 알림 시스템",
            "비용 분석 및 리포트"
        ]
    }

@app.get("/health")
def health():
    from datetime import datetime, timezone
    return {
        "status": "healthy",
        "service": "OhMySub",
        "version": "2.1.0",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# 인증 라우터 추가
app.include_router(auth_router, prefix="/auth", tags=["authentication"])

# API 라우터 추가
app.include_router(api_router, prefix="/api/v1", tags=["api"])

# 알림 시스템 라우터 추가
app.include_router(notification_router, prefix="/api/v1", tags=["notifications"])

# 대시보드 라우터 추가
app.include_router(dashboard_router, prefix="/api/v1", tags=["dashboard"])

# 회사 정보 확인 라우터 추가
app.include_router(company_router, prefix="/api/v1", tags=["company"])

# 정적 파일 서빙 (static 폴더)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/register", response_class=HTMLResponse)
def register_page():
    """회원가입 페이지"""
    return """
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>OhMySub - 회원가입</title>
        <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body class="bg-gray-50 min-h-screen flex items-center justify-center">
        <div class="max-w-md w-full space-y-8 px-4">
            <div class="text-center">
                <h1 class="text-3xl font-bold text-gray-900">
                    <i class="fas fa-credit-card text-blue-600 mr-2"></i>
                    OhMySub
                </h1>
                <h2 class="mt-6 text-xl font-medium text-gray-900">계정 만들기</h2>
                <p class="mt-2 text-sm text-gray-600">이미 계정이 있으신가요? 
                    <a href="/dashboard" class="text-blue-600 hover:text-blue-500">로그인하기</a>
                </p>
            </div>
            
            <div class="bg-white rounded-lg shadow-md p-8">
                <form id="registerForm" class="space-y-6">
                    <div>
                        <label for="name" class="block text-sm font-medium text-gray-700 mb-2">이름</label>
                        <input type="text" id="name" name="name" required 
                               class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                               placeholder="이름을 입력하세요">
                    </div>
                    
                    <div>
                        <label for="email" class="block text-sm font-medium text-gray-700 mb-2">이메일</label>
                        <input type="email" id="email" name="email" required 
                               class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                               placeholder="email@example.com">
                    </div>
                    
                    <div>
                        <label for="password" class="block text-sm font-medium text-gray-700 mb-2">비밀번호</label>
                        <input type="password" id="password" name="password" required 
                               class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                               placeholder="최소 8자 이상">
                        <p class="mt-1 text-sm text-gray-500">비밀번호는 최소 8자 이상이어야 합니다.</p>
                    </div>
                    
                    <div>
                        <label for="confirmPassword" class="block text-sm font-medium text-gray-700 mb-2">비밀번호 확인</label>
                        <input type="password" id="confirmPassword" name="confirmPassword" required 
                               class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                               placeholder="비밀번호를 다시 입력하세요">
                    </div>
                    
                    <div id="errorMessage" class="hidden bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
                    </div>
                    
                    <div id="successMessage" class="hidden bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-md">
                    </div>
                    
                    <button type="submit" id="submitBtn"
                            class="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition duration-200">
                        <span id="submitText">계정 만들기</span>
                        <i id="loadingIcon" class="fas fa-spinner fa-spin ml-2 hidden"></i>
                    </button>
                </form>
                
                <div class="mt-6 pt-6 border-t border-gray-200">
                    <p class="text-center text-sm text-gray-600">
                        OhMySub에 가입하면 
                        <a href="#" class="text-blue-600 hover:text-blue-500">이용약관</a> 및 
                        <a href="#" class="text-blue-600 hover:text-blue-500">개인정보처리방침</a>에 동의하는 것으로 간주됩니다.
                    </p>
                </div>
            </div>
        </div>

        <script>
            document.getElementById('registerForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const name = document.getElementById('name').value;
                const email = document.getElementById('email').value;
                const password = document.getElementById('password').value;
                const confirmPassword = document.getElementById('confirmPassword').value;
                
                // 비밀번호 확인
                if (password !== confirmPassword) {
                    showError('비밀번호가 일치하지 않습니다.');
                    return;
                }
                
                if (password.length < 8) {
                    showError('비밀번호는 최소 8자 이상이어야 합니다.');
                    return;
                }
                
                setLoading(true);
                hideMessages();
                
                try {
                    const response = await fetch('/auth/register', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            name: name,
                            email: email,
                            password: password
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        showSuccess('회원가입이 완료되었습니다! 로그인 페이지로 이동합니다...');
                        setTimeout(() => {
                            window.location.href = '/dashboard';
                        }, 2000);
                    } else {
                        showError(data.detail || '회원가입에 실패했습니다.');
                    }
                } catch (error) {
                    console.error('회원가입 오류:', error);
                    showError('회원가입 중 오류가 발생했습니다.');
                } finally {
                    setLoading(false);
                }
            });
            
            function showError(message) {
                const errorDiv = document.getElementById('errorMessage');
                errorDiv.textContent = message;
                errorDiv.classList.remove('hidden');
            }
            
            function showSuccess(message) {
                const successDiv = document.getElementById('successMessage');
                successDiv.textContent = message;
                successDiv.classList.remove('hidden');
            }
            
            function hideMessages() {
                document.getElementById('errorMessage').classList.add('hidden');
                document.getElementById('successMessage').classList.add('hidden');
            }
            
            function setLoading(loading) {
                const submitBtn = document.getElementById('submitBtn');
                const submitText = document.getElementById('submitText');
                const loadingIcon = document.getElementById('loadingIcon');
                
                if (loading) {
                    submitBtn.disabled = true;
                    submitText.textContent = '처리 중...';
                    loadingIcon.classList.remove('hidden');
                } else {
                    submitBtn.disabled = false;
                    submitText.textContent = '계정 만들기';
                    loadingIcon.classList.add('hidden');
                }
            }
        </script>
    </body>
    </html>
    """


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    """웹 대시보드 페이지"""
    return """
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>OhMySub - 구독 서비스 대시보드</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body class="bg-gray-50">
        <!-- 헤더 -->
        <header class="bg-white shadow-sm border-b">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="flex justify-between items-center py-4">
                    <div class="flex items-center">
                        <h1 class="text-2xl font-bold text-gray-900">
                            <i class="fas fa-credit-card text-blue-600 mr-2"></i>
                            OhMySub
                        </h1>
                    </div>
                    <div class="flex items-center space-x-4">
                        <button id="authBtn" class="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700">
                            로그인
                        </button>
                    </div>
                </div>
            </div>
        </header>

        <!-- 메인 콘텐츠 -->
        <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <!-- 인증 모달 -->
            <div id="authModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 hidden z-50">
                <div class="flex items-center justify-center min-h-screen">
                    <div class="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
                        <div class="p-6">
                            <h3 class="text-lg font-medium text-gray-900 mb-4">로그인</h3>
                            <form id="loginForm">
                                <div class="mb-4">
                                    <label class="block text-sm font-medium text-gray-700 mb-2">이메일</label>
                                    <input type="email" id="email" required class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                                </div>
                                <div class="mb-4">
                                    <label class="block text-sm font-medium text-gray-700 mb-2">비밀번호</label>
                                    <input type="password" id="password" required class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                                </div>
                                <div class="flex justify-end space-x-3">
                                    <button type="button" id="cancelAuth" class="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-md">취소</button>
                                    <button type="submit" class="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700">로그인</button>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            </div>

            <!-- 대시보드 콘텐츠 -->
            <div id="dashboardContent" class="hidden">
                <!-- 요약 카드 -->
                <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                    <div class="bg-white rounded-lg shadow p-6">
                        <div class="flex items-center">
                            <div class="flex-1">
                                <p class="text-sm font-medium text-gray-600">총 구독 서비스</p>
                                <p id="totalSubscriptions" class="text-2xl font-bold text-gray-900">0</p>
                            </div>
                            <div class="ml-4">
                                <i class="fas fa-list text-blue-600 text-2xl"></i>
                            </div>
                        </div>
                    </div>
                    
                    <div class="bg-white rounded-lg shadow p-6">
                        <div class="flex items-center">
                            <div class="flex-1">
                                <p class="text-sm font-medium text-gray-600">월 총 비용</p>
                                <p id="totalMonthlyCost" class="text-2xl font-bold text-gray-900">₩0</p>
                            </div>
                            <div class="ml-4">
                                <i class="fas fa-won-sign text-green-600 text-2xl"></i>
                            </div>
                        </div>
                    </div>
                    
                    <div class="bg-white rounded-lg shadow p-6">
                        <div class="flex items-center">
                            <div class="flex-1">
                                <p class="text-sm font-medium text-gray-600">읽지 않은 알림</p>
                                <p id="unreadNotifications" class="text-2xl font-bold text-gray-900">0</p>
                            </div>
                            <div class="ml-4">
                                <i class="fas fa-bell text-yellow-600 text-2xl"></i>
                            </div>
                        </div>
                    </div>
                    
                    <div class="bg-white rounded-lg shadow p-6">
                        <div class="flex items-center">
                            <div class="flex-1">
                                <p class="text-sm font-medium text-gray-600">갱신 예정</p>
                                <p id="upcomingRenewals" class="text-2xl font-bold text-gray-900">0</p>
                            </div>
                            <div class="ml-4">
                                <i class="fas fa-calendar text-red-600 text-2xl"></i>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 차트 섹션 -->
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                    <!-- 비용 추이 차트 -->
                    <div class="bg-white rounded-lg shadow p-6">
                        <h3 class="text-lg font-medium text-gray-900 mb-4">월별 비용 추이</h3>
                        <canvas id="costTrendChart"></canvas>
                    </div>
                    
                    <!-- 카테고리별 분석 차트 -->
                    <div class="bg-white rounded-lg shadow p-6">
                        <h3 class="text-lg font-medium text-gray-900 mb-4">카테고리별 비용</h3>
                        <canvas id="categoryChart"></canvas>
                    </div>
                </div>

                <!-- 구독 서비스 목록 -->
                <div class="bg-white rounded-lg shadow">
                    <div class="px-6 py-4 border-b border-gray-200">
                        <h3 class="text-lg font-medium text-gray-900">구독 서비스 목록</h3>
                    </div>
                    <div class="p-6">
                        <div id="subscriptionsList" class="space-y-4">
                            <!-- 구독 서비스 목록이 여기에 동적으로 로드됩니다 -->
                        </div>
                    </div>
                </div>

                <!-- 최근 알림 -->
                <div class="bg-white rounded-lg shadow mt-6">
                    <div class="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
                        <h3 class="text-lg font-medium text-gray-900">최근 알림</h3>
                        <div class="space-x-2">
                            <button onclick="generateRenewalNotifications()" class="bg-blue-600 text-white px-3 py-1 rounded text-sm hover:bg-blue-700">
                                갱신 알림 생성
                            </button>
                            <button onclick="refreshNotifications()" class="bg-gray-600 text-white px-3 py-1 rounded text-sm hover:bg-gray-700">
                                새로고침
                            </button>
                        </div>
                    </div>
                    <div class="p-6">
                        <div id="notificationsList" class="space-y-4">
                            <!-- 알림 목록이 여기에 동적으로 로드됩니다 -->
                        </div>
                    </div>
                </div>
            </div>

            <!-- 로그인 안내 -->
            <div id="loginPrompt" class="text-center py-12">
                <i class="fas fa-lock text-gray-400 text-6xl mb-4"></i>
                <h2 class="text-2xl font-bold text-gray-900 mb-2">로그인이 필요합니다</h2>
                <p class="text-gray-600 mb-6">구독 서비스 관리를 위해 로그인해주세요.</p>
                <button onclick="showAuthModal()" class="bg-blue-600 text-white px-6 py-3 rounded-md hover:bg-blue-700">
                    로그인하기
                </button>
            </div>
        </main>

        <script>
            let authToken = localStorage.getItem('authToken');
            let userInfo = null;

            // 페이지 로드 시 초기화
            document.addEventListener('DOMContentLoaded', function() {
                if (authToken) {
                    loadDashboard();
                } else {
                    showLoginPrompt();
                }
            });

            // 인증 모달 표시
            function showAuthModal() {
                document.getElementById('authModal').classList.remove('hidden');
            }

            // 인증 모달 숨기기
            function hideAuthModal() {
                document.getElementById('authModal').classList.add('hidden');
            }

            // 로그인 프롬프트 표시
            function showLoginPrompt() {
                document.getElementById('loginPrompt').classList.remove('hidden');
                document.getElementById('dashboardContent').classList.add('hidden');
                document.getElementById('authBtn').textContent = '로그인';
            }

            // 대시보드 표시
            function showDashboard() {
                document.getElementById('loginPrompt').classList.add('hidden');
                document.getElementById('dashboardContent').classList.remove('hidden');
                document.getElementById('authBtn').textContent = '로그아웃';
            }

            // 이벤트 리스너
            document.getElementById('authBtn').addEventListener('click', function() {
                if (authToken) {
                    logout();
                } else {
                    showAuthModal();
                }
            });

            document.getElementById('cancelAuth').addEventListener('click', hideAuthModal);

            document.getElementById('loginForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                const email = document.getElementById('email').value;
                const password = document.getElementById('password').value;

                try {
                    const response = await fetch('/auth/login', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ email, password })
                    });

                    if (response.ok) {
                        const data = await response.json();
                        authToken = data.access_token;
                        userInfo = data.user;
                        localStorage.setItem('authToken', authToken);
                        hideAuthModal();
                        loadDashboard();
                    } else {
                        alert('로그인에 실패했습니다.');
                    }
                } catch (error) {
                    console.error('로그인 오류:', error);
                    alert('로그인 중 오류가 발생했습니다.');
                }
            });

            // 로그아웃
            function logout() {
                authToken = null;
                userInfo = null;
                localStorage.removeItem('authToken');
                showLoginPrompt();
            }

            // 대시보드 데이터 로드
            async function loadDashboard() {
                try {
                    showDashboard();
                    
                    // 구독 서비스 목록 로드
                    await loadSubscriptions();
                    
                    // 알림 목록 로드
                    await loadNotifications();
                    
                    // 비용 분석 로드
                    await loadCostAnalysis();
                    
                } catch (error) {
                    console.error('대시보드 로드 오류:', error);
                }
            }

            // 구독 서비스 목록 로드
            async function loadSubscriptions() {
                try {
                    const response = await fetch('/api/v1/subscriptions', {
                        headers: {
                            'Authorization': `Bearer ${authToken}`
                        }
                    });

                    if (response.ok) {
                        const subscriptions = await response.json();
                        document.getElementById('totalSubscriptions').textContent = subscriptions.length;
                        
                        const totalCost = subscriptions.reduce((sum, sub) => sum + sub.monthly_fee, 0);
                        document.getElementById('totalMonthlyCost').textContent = `₩${totalCost.toLocaleString()}`;
                        
                        renderSubscriptionsList(subscriptions);
                    }
                } catch (error) {
                    console.error('구독 서비스 로드 오류:', error);
                }
            }

            // 알림 목록 로드
            async function loadNotifications() {
                try {
                    const response = await fetch('/api/v1/notifications/unread/count', {
                        headers: {
                            'Authorization': `Bearer ${authToken}`
                        }
                    });

                    if (response.ok) {
                        const data = await response.json();
                        document.getElementById('unreadNotifications').textContent = data.unread_count;
                    }

                    // 최근 알림 목록
                    const notificationsResponse = await fetch('/api/v1/notifications?limit=5', {
                        headers: {
                            'Authorization': `Bearer ${authToken}`
                        }
                    });

                    if (notificationsResponse.ok) {
                        const notifications = await notificationsResponse.json();
                        renderNotificationsList(notifications);
                    }
                } catch (error) {
                    console.error('알림 로드 오류:', error);
                }
            }

            // 비용 분석 로드
            async function loadCostAnalysis() {
                try {
                    // 대시보드 요약에서 차트 데이터 가져오기
                    const response = await fetch('/api/v1/dashboard/summary', {
                        headers: {
                            'Authorization': `Bearer ${authToken}`
                        }
                    });

                    if (response.ok) {
                        const data = await response.json();
                        
                        // 비용 추이 차트 (더미 데이터)
                        const costTrends = generateDummyCostTrends(data.summary.total_monthly_cost);
                        renderCostTrendChart(costTrends);
                        
                        // 카테고리 차트
                        const categoryBreakdown = data.category_stats.map(stat => ({
                            category: stat.category,
                            total_cost: stat.total_cost,
                            subscription_count: stat.count,
                            average_cost: stat.total_cost / stat.count,
                            percentage_of_total: stat.percentage,
                            trend: 'stable'
                        }));
                        renderCategoryChart(categoryBreakdown);
                    } else {
                        console.error('대시보드 API 오류:', response.status);
                        // 차트 영역에 오류 메시지 표시
                        document.getElementById('costTrendChart').parentElement.innerHTML = '<p class="text-red-600">비용 추이 차트를 불러올 수 없습니다.</p>';
                        document.getElementById('categoryChart').parentElement.innerHTML = '<p class="text-red-600">카테고리 차트를 불러올 수 없습니다.</p>';
                    }
                } catch (error) {
                    console.error('비용 분석 로드 오류:', error);
                    // 차트 영역에 오류 메시지 표시
                    document.getElementById('costTrendChart').parentElement.innerHTML = '<p class="text-red-600">비용 추이 차트를 불러올 수 없습니다.</p>';
                    document.getElementById('categoryChart').parentElement.innerHTML = '<p class="text-red-600">카테고리 차트를 불러올 수 없습니다.</p>';
                }
            }

            // 더미 비용 추이 데이터 생성
            function generateDummyCostTrends(currentCost) {
                const trends = [];
                const today = new Date();
                
                for (let i = 5; i >= 0; i--) {
                    const date = new Date(today);
                    date.setMonth(date.getMonth() - i);
                    
                    trends.push({
                        date: date.toISOString().split('T')[0],
                        total_cost: currentCost + (Math.random() * 10000 - 5000)
                    });
                }
                
                return trends;
            }

            // 구독 서비스 목록 렌더링
            function renderSubscriptionsList(subscriptions) {
                const container = document.getElementById('subscriptionsList');
                container.innerHTML = subscriptions.map(sub => `
                    <div class="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                        <div class="flex-1">
                            <h4 class="font-medium text-gray-900">${sub.service_name}</h4>
                            <p class="text-sm text-gray-600">${sub.category || '기타'}</p>
                        </div>
                        <div class="text-right">
                            <p class="font-bold text-gray-900">₩${sub.monthly_fee.toLocaleString()}/월</p>
                            <p class="text-sm text-gray-600">다음 결제: ${sub.next_billing_date || 'N/A'}</p>
                        </div>
                    </div>
                `).join('');
            }

            // 알림 목록 렌더링
            function renderNotificationsList(notifications) {
                const container = document.getElementById('notificationsList');
                if (notifications.length === 0) {
                    container.innerHTML = '<p class="text-gray-600">알림이 없습니다.</p>';
                    return;
                }

                container.innerHTML = notifications.map(notification => `
                    <div class="flex items-start space-x-3 p-3 ${notification.status === 'pending' ? 'bg-blue-50' : ''} rounded-lg">
                        <div class="flex-shrink-0">
                            <i class="fas fa-bell text-${notification.priority === 'high' ? 'red' : 'blue'}-600"></i>
                        </div>
                        <div class="flex-1">
                            <h4 class="font-medium text-gray-900">${notification.title}</h4>
                            <p class="text-sm text-gray-600">${notification.message}</p>
                            <p class="text-xs text-gray-500 mt-1">${new Date(notification.created_at).toLocaleString()}</p>
                        </div>
                    </div>
                `).join('');
            }

            // 비용 추이 차트 렌더링
            function renderCostTrendChart(trends) {
                const ctx = document.getElementById('costTrendChart').getContext('2d');
                new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: trends.map(t => new Date(t.date).toLocaleDateString()),
                        datasets: [{
                            label: '월별 비용',
                            data: trends.map(t => t.total_cost),
                            borderColor: 'rgb(59, 130, 246)',
                            backgroundColor: 'rgba(59, 130, 246, 0.1)',
                            tension: 0.1
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: {
                                    callback: function(value) {
                                        return '₩' + value.toLocaleString();
                                    }
                                }
                            }
                        }
                    }
                });
            }

            // 카테고리 차트 렌더링
            function renderCategoryChart(categories) {
                const ctx = document.getElementById('categoryChart').getContext('2d');
                new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: categories.map(c => c.category),
                        datasets: [{
                            data: categories.map(c => c.total_cost),
                            backgroundColor: [
                                '#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6',
                                '#06B6D4', '#84CC16', '#F97316', '#EC4899'
                            ]
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: {
                                position: 'bottom'
                            }
                        }
                    }
                });
            }

            // 갱신 알림 생성
            async function generateRenewalNotifications() {
                try {
                    const response = await fetch('/api/v1/renewal-reminders/generate', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${authToken}`
                        }
                    });

                    if (response.ok) {
                        const data = await response.json();
                        alert(`✅ ${data.message}`);
                        // 알림 목록 새로고침
                        await loadNotifications();
                        // 대시보드 요약 새로고침
                        await loadDashboard();
                    } else {
                        alert('❌ 갱신 알림 생성에 실패했습니다.');
                    }
                } catch (error) {
                    console.error('갱신 알림 생성 오류:', error);
                    alert('❌ 갱신 알림 생성 중 오류가 발생했습니다.');
                }
            }

            // 알림 목록 새로고침
            async function refreshNotifications() {
                try {
                    await loadNotifications();
                    alert('✅ 알림 목록이 새로고침되었습니다.');
                } catch (error) {
                    console.error('알림 새로고침 오류:', error);
                    alert('❌ 알림 새로고침 중 오류가 발생했습니다.');
                }
            }
        </script>
    </body>
    </html>
    """
