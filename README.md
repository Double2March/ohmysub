## ohmysub – 구독 서비스 관리 프로토타입

### 🚀 주요 기능
- **AI 기반 구독 서비스 자동 감지**: LLM을 사용한 지능형 거래 패턴 분석
- **실시간 데이터 처리**: 오픈뱅킹 API 연동 (현재는 스텁 데이터)
- **구독 패턴 분석**: 반복 거래, 비용 변동, 주기 추정
- **RESTful API**: FastAPI 기반 현대적인 웹 API

### 🛠️ 실행 방법

#### 1) 가상환경 생성 및 활성화
```bash
# Python 3.12 이상 필요
python3.12 -m venv .venv
. .venv/Scripts/Activate.ps1  # Windows PowerShell
# 또는
source .venv/bin/activate     # Linux/Mac
```

#### 2) 의존성 설치
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3) LLM 설정 (선택사항)
LLM을 사용하려면 다음 중 하나를 설정하세요:

**Ollama 사용 (로컬):**
```bash
# Ollama 설치 후
export OLLAMA_BASE_URL=http://localhost:11434
export OLLAMA_MODEL=llama2
```

**OpenAI 사용:**
```bash
export OPENAI_API_KEY=your_api_key_here
```

**설정하지 않으면 스텁 모드로 동작합니다.**

#### 4) 서버 실행
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 📡 API 엔드포인트

#### 기본 엔드포인트
- `GET /` : 서비스 정보 및 상태
- `GET /health` : 헬스체크
- `GET /docs` : Swagger UI 문서

#### 데이터 처리
- `POST /api/v1/ingest` : 거래 데이터 수집 및 분석
- `GET /api/v1/subscriptions` : 구독 서비스 목록 조회

#### LLM 분석 (새로 추가)
- `GET /api/v1/analyze/patterns` : 구독 패턴 분석
- `GET /api/v1/llm/status` : LLM 연결 상태 확인

### 🏗️ 시스템 구성

```
app/
├── main.py                    # FastAPI 앱 초기화
├── api/
│   └── routes.py             # API 라우팅 정의
├── schemas.py                 # Pydantic 데이터 모델
├── services/
│   ├── openbanking_client.py # 오픈뱅킹 클라이언트 (스텁)
│   ├── standardizer.py       # 데이터 표준화 파이프라인
│   └── llm_analyzer.py       # LLM 분석 엔진 (Ollama/OpenAI)
└── store.py                   # 인메모리 데이터 저장소
```

### 🔧 LLM 연동 설정

#### Ollama 설정
1. [Ollama 설치](https://ollama.ai/)
2. 모델 다운로드: `ollama pull llama2`
3. 환경 변수 설정:
   ```bash
   export OLLAMA_BASE_URL=http://localhost:11434
   export OLLAMA_MODEL=llama2
   ```

#### OpenAI 설정
1. OpenAI API 키 발급
2. 환경 변수 설정:
   ```bash
   export OPENAI_API_KEY=sk-...
   ```

### 📊 사용 예시

#### 1. 데이터 수집 및 분석
```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
     -H "Content-Type: application/json" \
     -d '{"user_id": "test_user"}'
```

#### 2. 구독 서비스 조회
```bash
curl "http://localhost:8000/api/v1/subscriptions"
```

#### 3. LLM 패턴 분석
```bash
curl "http://localhost:8000/api/v1/analyze/patterns"
```

### 🎯 개발 상태

#### ✅ 완료된 기능
- 기본 FastAPI 구조
- 스텁 오픈뱅킹 클라이언트
- 데이터 표준화 파이프라인
- LLM 연동 (Ollama/OpenAI)
- 구독 서비스 자동 감지
- 패턴 분석 API

#### 🔄 다음 단계 (Phase 2)
- [ ] 영구 저장소 구현 (SQLite/PostgreSQL)
- [ ] 거래 데이터 히스토리 관리
- [ ] 중복 거래 감지 및 처리
- [ ] 데이터 백업 및 복구

### 📝 참고사항
- 현재는 프로토타입으로 외부 API 호출 없이 랜덤/고정 더미 데이터를 사용합니다
- LLM이 설정되지 않으면 자동으로 스텁 모드로 전환됩니다
- 모든 데이터는 메모리에 저장되므로 서버 재시작 시 초기화됩니다


user1@test.com (김구독러버) - OTT 서비스 애호가
7개 구독 서비스, 72,461원
3개 카테고리: entertainment(62,061원), music(5,500원), software(4,900원)

user2@test.com (이음악러버) - 음악 서비스 전문가
9개 구독 서비스, 92,561원
4개 카테고리: music(44,761원), entertainment(27,800원), health(12,000원), software(8,000원)

user3@test.com (박소프트웨어) - 개발자
9개 구독 서비스, 142,361원
4개 카테고리: software(68,000원), education(39,000원), entertainment(24,361원), music(11,000원)

user4@test.com (최게이머) - 게임 서비스 구독자
8개 구독 서비스, 63,700원
4개 카테고리: gaming(36,300원), entertainment(13,900원), health(8,000원), music(5,500원)

user5@test.com (정교육러버) - 온라인 교육 서비스
12개 구독 서비스, 226,361원
5개 카테고리: education(123,000원), software(56,000원), entertainment(24,361원), health(12,000원), music(11,000원)

user6@test.com (강헬스러버) - 건강/피트니스 서비스
11개 구독 서비스, 182,400원
5개 카테고리: health(82,000원), software(42,000원), education(39,000원), entertainment(13,900원), music(5,500원)

user7@test.com (윤미니멀) - 최소한의 구독 서비스
10개 구독 서비스, 97,100원
4개 카테고리: music(36,400원), entertainment(27,800원), software(20,900원), health(12,000원)

user8@test.com (임프리미엄) - 프리미엄 서비스 구독자
10개 구독 서비스, 201,661원
7개 카테고리: entertainment(56,261원), health(45,000원), education(39,000원), software(22,000원), music(14,000원), appstore(16,500원), gaming(8,900원)

graph TD
    A[클라이언트 요청] --> B[POST /api/v1/ingest]
    B --> C[ExternalCardAPIClient]
    C --> D[외부 카드사 API 호출]
    D --> E[Raw 거래 데이터]
    E --> F[Standardizer]
    F --> G[표준화된 거래 데이터]
    G --> H[LlmSubscriptionAnalyzer]
    H --> I{LLM 사용 가능?}
    I -->|Yes| J[OpenAI/Ollama API 호출]
    I -->|No| K[스텁 로직 사용]
    J --> L[구독 서비스 감지]
    K --> L
    L --> M[DatabaseStore]
    M --> N[SQLite 저장]
    N --> O[클라이언트 응답]
    
    P[GET /api/v1/subscriptions] --> Q[DatabaseStore]
    Q --> R[SQLite 조회]
    R --> S[구독 서비스 목록 반환]

    baemin
    

    claude 
    

    coupang
    
    gemini
    
    genie
    

    melon
    

    netflix
    

    openai
    

    spotify
    

    spotv
    

    tiving
    

    wavve
    

    yogiyo
    

    youtube
    