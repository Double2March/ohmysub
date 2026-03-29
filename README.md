## ohmysub - AI 기반 구독 서비스 관리 플랫폼

카드 거래 데이터를 분석하여 구독 서비스를 자동 감지하고, 비용 현황을 한눈에 파악할 수 있는 백엔드 API 서비스입니다.

### 주요 기능

- **구독 서비스 자동 감지**: 거래 내역에서 키워드 매칭 + 반복 결제 패턴 분석으로 구독 서비스 식별
- **LLM 연동 (선택)**: OpenAI / Ollama 연동 시 AI 기반 거래 패턴 분석 (미설정 시 규칙 기반 스텁 모드)
- **비용 분석 대시보드**: 카테고리별 비용, 월별 추이, 고비용 서비스 경고
- **알림 시스템**: 구독 갱신 리마인더, 비용 경고 알림
- **사용자 인증**: JWT + bcrypt 기반 회원가입/로그인
- **SQLite 영구 저장소**: SQLAlchemy ORM, 8개 테이블 모델

### 기술 스택

| 구분 | 기술 |
|------|------|
| Backend | FastAPI + Python 3.12 |
| Database | SQLite + SQLAlchemy ORM |
| 인증 | JWT (python-jose) + bcrypt (passlib) |
| AI/LLM | OpenAI API / Ollama (선택, 스텁 모드 기본) |
| AWS | Bedrock Agent 연동 (선택, boto3) |

### 실행 방법

```bash
# 1) 의존성 설치
pip install -r requirements.txt

# 2) 서버 실행
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 3) API 문서 확인
# http://localhost:8000/docs (Swagger UI)
```

#### LLM 설정 (선택)

설정하지 않으면 키워드 매칭 + 패턴 분석 기반의 스텁 모드로 동작합니다.

```bash
# Ollama (로컬)
export OLLAMA_BASE_URL=http://localhost:11434
export OLLAMA_MODEL=llama2

# 또는 OpenAI
export OPENAI_API_KEY=your_api_key
```

### API 엔드포인트

#### 인증
| Method | Path | 설명 |
|--------|------|------|
| POST | `/auth/register` | 회원가입 |
| POST | `/auth/login` | 로그인 (JWT 토큰 발급) |
| GET | `/auth/me` | 내 정보 조회 |
| PUT | `/auth/me` | 내 정보 수정 |
| POST | `/auth/change-password` | 비밀번호 변경 |

#### 핵심 API (인증 필요)
| Method | Path | 설명 |
|--------|------|------|
| POST | `/api/v1/ingest` | 거래 데이터 수집 및 구독 감지 |
| GET | `/api/v1/subscriptions` | 구독 서비스 목록 |
| GET | `/api/v1/subscriptions/summary` | 구독 요약 (총 비용, 카테고리별) |
| GET | `/api/v1/subscriptions/search?query=` | 구독 서비스 검색 |
| DELETE | `/api/v1/subscriptions/{name}` | 구독 서비스 삭제 |
| GET | `/api/v1/transactions` | 거래 내역 조회 |

#### 분석/대시보드 (인증 필요)
| Method | Path | 설명 |
|--------|------|------|
| GET | `/api/v1/dashboard/summary` | 종합 대시보드 |
| GET | `/api/v1/cost-analysis/quick` | 빠른 비용 분석 |
| POST | `/api/v1/cost-analysis` | 기간별 상세 비용 분석 |
| GET | `/api/v1/analyze/patterns` | LLM 구독 패턴 분석 |

#### 알림 (인증 필요)
| Method | Path | 설명 |
|--------|------|------|
| GET | `/api/v1/notifications` | 알림 목록 |
| GET | `/api/v1/renewal-reminders` | 갱신 예정 서비스 |
| POST | `/api/v1/renewal-reminders/generate` | 갱신 알림 생성 |

#### 유틸리티
| Method | Path | 설명 |
|--------|------|------|
| GET | `/health` | 헬스체크 |
| GET | `/api/v1/llm/status` | LLM 연결 상태 |
| GET | `/api/v1/database/status` | DB 연결 상태 |
| POST | `/api/v1/mock-test?company=kb&id=user` | 모의 구독 데이터 생성 |

### 시스템 구조

```
app/
├── main.py                        # FastAPI 앱, 라우터 등록, CORS
├── auth_service.py                # 회원가입/로그인/비밀번호 변경
├── auth_utils.py                  # JWT 토큰 생성/검증, bcrypt 해싱
├── notification_service.py        # 알림, 비용 분석, 갱신 리마인더
├── api/
│   ├── external_client.py         # 카드사 API 클라이언트 (8개 카드사 mock)
│   └── stub_client.py             # 최소 스텁 클라이언트
├── database/
│   ├── connection.py              # SQLAlchemy 모델 정의 (8개 테이블)
│   └── store.py                   # DB CRUD 저장소
├── llm/
│   ├── analyzer.py                # 구독 감지 (LLM/스텁 모드)
│   └── bedrock_agent.py           # AWS Bedrock Agent 연동 (선택)
├── routes/
│   ├── routes.py                  # 핵심 API (ingest, subscriptions)
│   ├── auth_routes.py             # 인증 API
│   ├── dashboard_routes.py        # 대시보드 API
│   ├── notification_routes.py     # 알림 API
│   ├── company_routes.py          # Bedrock/mock 테스트 API
│   └── mock_data_generator.py     # 모의 데이터 생성기
├── schemas/
│   ├── main.py                    # CardPayment, SubscriptionItem 등
│   ├── auth.py                    # User, Token 스키마
│   └── notification.py            # 알림, 비용분석 스키마
└── services/
    ├── standardizer.py            # 거래 데이터 표준화
    └── icon_service.py            # 서비스 아이콘 URL 매핑
```

### 시연 흐름

```bash
# 1. 회원가입
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@test.com","password":"demo1234","name":"DemoUser"}'

# 2. 로그인 (토큰 획득)
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@test.com","password":"demo1234"}' | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 3. 거래 데이터 수집 + 구독 감지
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo","fintech_use_num":"kb-card-api"}'

# 4. 감지된 구독 서비스 확인
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/subscriptions

# 5. 대시보드 조회
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/dashboard/summary
```

### 개발 상태

> 1박2일 해커톤에서 제작한 프로토타입입니다. 시연 목적의 PoC(Proof of Concept)입니다.

#### 동작하는 기능
- 회원가입/로그인/JWT 인증 플로우
- 카드사 mock 데이터 기반 거래 수집 (8개 카드사)
- 키워드 + 패턴 매칭 기반 구독 서비스 자동 감지 (30+ 서비스)
- SQLite 영구 저장 (거래, 구독, 사용자, 알림)
- 구독 목록/요약/검색/삭제 CRUD
- 비용 분석 (카테고리별, 월별 추이, 권장사항)
- 대시보드 종합 조회
- 알림 조회/갱신 리마인더
- LLM 연동 (OpenAI/Ollama, 미설정 시 스텁)
- 모의 구독 데이터 생성 API

#### 참고사항
- 실제 은행/카드사 API 연동 없음 (mock 데이터 사용)
- 알림은 수동 API 호출로만 생성 (스케줄러 없음)
- 테스트 코드 미작성
- 프론트엔드 없음 (API only)

### 모의 사용자 데이터

| 사용자 | 특성 | 구독 수 | 월 비용 |
|--------|------|---------|---------|
| user1@test.com (김구독러버) | OTT 애호가 | 7개 | 72,461원 |
| user2@test.com (이음악러버) | 음악 서비스 전문가 | 9개 | 92,561원 |
| user3@test.com (박소프트웨어) | 개발자 | 9개 | 142,361원 |
| user4@test.com (최게이머) | 게임 구독자 | 8개 | 63,700원 |
| user5@test.com (정교육러버) | 온라인 교육 | 12개 | 226,361원 |
| user6@test.com (강헬스러버) | 건강/피트니스 | 11개 | 182,400원 |
| user7@test.com (윤미니멀) | 최소 구독 | 10개 | 97,100원 |
| user8@test.com (임프리미엄) | 프리미엄 구독 | 10개 | 201,661원 |
