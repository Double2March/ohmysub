# 카드 거래 데이터 생성 람다 함수

API 스키마를 기반으로 카드사별 랜덤 결제 데이터를 생성하는 AWS Lambda 함수입니다.

## 기능

- **지원 카드사**: KB, SA, HY, NH, KA (5개)
- **구독 서비스**: 최소 5개 이상의 구독 서비스 포함
- **일반 거래**: 구독 서비스 외 일반 결제내역 포함
- **랜덤 데이터**: 매번 호출 시 다른 랜덤 데이터 생성
- **API 스키마 준수**: 카드 결제내역 API 스키마에 맞는 데이터 생성

## 구독 서비스 카테고리

### 1. Music (음악)
- **Spotify**: 베이직 11,000원 / 스탠다드 14,000원 / 프리미엄 17,000원
- **Genie Music**: 베이직 8,900원 / 스탠다드 11,900원 / 프리미엄 14,900원
- **Melon**: 베이직 7,900원 / 스탠다드 10,900원 / 프리미엄 13,900원

### 2. OTT (영상 스트리밍)
- **Netflix**: 베이직 9,900원 / 스탠다드 13,900원 / 프리미엄 17,000원
- **Wavve**: 베이직 8,900원 / 스탠다드 12,900원 / 프리미엄 16,000원
- **Tving**: 베이직 7,900원 / 스탠다드 11,900원 / 프리미엄 15,000원

### 3. Shopping (쇼핑/배달)
- **Baemin**: 스탠다드 4,900원 (배민 회원권)
- **Yogiyo**: 스탠다드 3,900원 (요기요 회원권)
- **Coupang**: 스탠다드 2,900원 (쿠팡 회원권)

### 4. Streaming (스트리밍)
- **YouTube Premium**: 베이직 10,461원 / 스탠다드 13,461원 / 프리미엄 16,461원
- **SPOTV**: 베이직 12,000원 / 스탠다드 15,000원 / 프리미엄 18,000원

### 5. Tools (도구)
- **Claude**: 베이직 15,000원 / 스탠다드 22,000원 / 프리미엄 30,000원
- **ChatGPT**: 베이직 16,000원 / 스탠다드 23,000원 / 프리미엄 31,000원
- **Google Gemini**: 베이직 17,000원 / 스탠다드 24,000원 / 프리미엄 32,000원

## 배포 방법

### 1. AWS CLI 설정
```bash
aws configure
```

### 2. IAM 역할 생성
```bash
# 람다 실행 역할 생성
aws iam create-role \
  --role-name lambda-execution-role \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "lambda.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

# 기본 실행 정책 연결
aws iam attach-role-policy \
  --role-name lambda-execution-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
```

### 3. 람다 함수 배포
```bash
# 배포 스크립트 실행 권한 부여
chmod +x deploy.sh

# 배포 실행
./deploy.sh
```

## 사용 방법

### 1. 람다 함수 직접 호출
```python
import boto3
import json

lambda_client = boto3.client('lambda')

payload = {
    'companies': ['KB', 'SA'],
    'user_id': 'user1@test.com',
    'months': 3
}

response = lambda_client.invoke(
    FunctionName='card-transaction-generator',
    InvocationType='RequestResponse',
    Payload=json.dumps(payload)
)

result = json.loads(response['Payload'].read())
print(json.dumps(result, indent=2, ensure_ascii=False))
```

### 2. HTTP 요청 (함수 URL 사용)
```bash
curl -X POST https://your-function-url.lambda-url.us-east-1.on.aws/ \
  -H 'Content-Type: application/json' \
  -d '{
    "companies": ["KB", "SA", "HY"],
    "user_id": "user1@test.com",
    "months": 3
  }'
```

### 3. Bedrock Agent에서 호출
```python
# Bedrock Agent 프롬프트에서 람다 함수 호출 지시
"""
람다 함수를 사용하여 각 은행의 카드 거래 데이터를 생성합니다:
- 함수명: card-transaction-generator
- 입력 파라미터: {"companies": ["KB", "SA"], "user_id": "user1@test.com", "months": 3}
"""
```

## 입력 파라미터

| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| `companies` | Array | ✅ | 카드사 리스트 (KB, SA, HY, NH, KA) |
| `user_id` | String | ✅ | 사용자 ID |
| `months` | Integer | ❌ | 생성할 월 수 (기본값: 3) |

## 응답 형식

```json
{
  "success": true,
  "message": "Generated card transactions for 2 banks",
  "data": {
    "KB": {
      "bank_code": "KB",
      "user_id": "user1@test.com",
      "total_transactions": 45,
      "months": 3,
      "transactions": [
        {
          "api_tran_id": "uuid",
          "api_tran_dtm": "20241201120000000",
          "rsp_code": "A0000",
          "bank_tran_id": "KB123456789",
          "bank_tran_date": "20241201",
          "bank_code_tran": "kb",
          "bill_list": [
            {
              "charge_month": "202412",
              "settlement_seq_no": "001",
              "card_id": "card_kb_1234",
              "charge_amt": "13900",
              "settlement_day": "15",
              "settlement_date": "20241215",
              "credit_check_type": "01"
            }
          ]
        }
      ]
    }
  },
  "summary": {
    "total_banks": 2,
    "total_transactions": 90,
    "generated_at": "2024-12-01T12:00:00"
  }
}
```

## 테스트

### 로컬 테스트
```bash
cd lambda_functions
python test_lambda.py
```

### AWS 배포 후 테스트
```bash
# AWS SDK 테스트
python test_lambda.py

# 함수 URL 테스트
curl -X POST https://your-function-url.lambda-url.us-east-1.on.aws/ \
  -H 'Content-Type: application/json' \
  -d '{"companies": ["KB"], "user_id": "test@example.com", "months": 1}'
```

## 데이터 특징

### 구독 서비스 패턴
- **정기성**: 2개월 이상 1달 간격으로 동일한 날짜에 동일한 금액으로 결제
- **구독 타입**: basic, standard, premium 등급별 가격 차등 적용 (shopping은 standard만)
- **서비스별 고유 가격**: 각 서비스마다 겹치지 않는 고유한 가격 설정
- **다양성**: 최소 5개 이상의 구독 서비스 포함
- **카테고리**: music, ott, shopping, streaming, tools
- **일관성**: 각 구독 서비스마다 고유한 결제일과 구독 타입 유지

### 일반 거래 패턴
- **랜덤성**: 랜덤한 날짜와 금액으로 결제
- **다양성**: 20개 이상의 일반 상점 포함
- **카테고리**: food, beauty, convenience, grocery, books, entertainment, payment, banking

### 데이터 품질
- **API 스키마 준수**: 모든 필드가 API 스키마에 맞게 생성
- **고유성**: 각 거래마다 고유한 ID 생성
- **일관성**: 은행 코드, 사용자 ID 등 일관된 데이터

## 주의사항

1. **AWS 자격증명**: 배포 및 테스트 시 AWS 자격증명이 필요합니다.
2. **리전 설정**: 기본 리전은 `us-east-1`입니다. 필요시 변경하세요.
3. **메모리 제한**: 람다 함수 메모리는 256MB로 설정되어 있습니다.
4. **타임아웃**: 함수 실행 시간은 30초로 제한되어 있습니다.

## 문제 해결

### 일반적인 오류
- **403 Forbidden**: IAM 권한 부족
- **404 Not Found**: 함수명 또는 리전 오류
- **500 Internal Server Error**: 함수 내부 오류

### 로그 확인
```bash
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/card-transaction-generator"
```
