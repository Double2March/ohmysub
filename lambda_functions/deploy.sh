#!/bin/bash

# 람다 함수 배포 스크립트

FUNCTION_NAME="card-transaction-generator"
REGION="us-east-1"
RUNTIME="python3.9"
HANDLER="card_transaction_generator.lambda_handler"
ROLE_ARN="arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role"

echo "=== 카드 거래 데이터 생성 람다 함수 배포 ==="

# 1. 패키지 생성
echo "1. 패키지 생성 중..."
mkdir -p package
pip install -r requirements.txt -t package/
cp card_transaction_generator.py package/

# 2. ZIP 파일 생성
echo "2. ZIP 파일 생성 중..."
cd package
zip -r ../lambda_function.zip .
cd ..

# 3. 람다 함수 생성 또는 업데이트
echo "3. 람다 함수 배포 중..."

# 함수가 존재하는지 확인
if aws lambda get-function --function-name $FUNCTION_NAME --region $REGION > /dev/null 2>&1; then
    echo "기존 함수 업데이트 중..."
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://lambda_function.zip \
        --region $REGION
else
    echo "새 함수 생성 중..."
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --runtime $RUNTIME \
        --role $ROLE_ARN \
        --handler $HANDLER \
        --zip-file fileb://lambda_function.zip \
        --region $REGION \
        --timeout 30 \
        --memory-size 256
fi

# 4. 정리
echo "4. 임시 파일 정리 중..."
rm -rf package lambda_function.zip

echo "=== 배포 완료 ==="
echo "함수명: $FUNCTION_NAME"
echo "리전: $REGION"
echo "핸들러: $HANDLER"

# 함수 URL 생성 (선택사항)
echo "5. 함수 URL 생성 중..."
aws lambda create-function-url-config \
    --function-name $FUNCTION_NAME \
    --auth-type NONE \
    --region $REGION

echo "함수 URL이 생성되었습니다."
echo "사용 예시:"
echo "curl -X POST https://YOUR_FUNCTION_URL.lambda-url.us-east-1.on.aws/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"companies\": [\"KB\", \"SA\"], \"user_id\": \"user1@test.com\", \"months\": 3}'"
