@echo off
echo 🚀 OhMySub 서버 시작 중...
echo ==================================================

REM 가상환경 활성화
call venv\Scripts\activate.bat

REM 서버 실행
python run_server.py

pause
