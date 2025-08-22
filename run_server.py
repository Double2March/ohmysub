#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import uvicorn
import os
import sys

def run_server():
    """OhMySub 서버 실행"""
    
    print("🚀 OhMySub 서버 시작 중...")
    print("=" * 50)
    
    # 서버 설정
    host = "0.0.0.0"
    port = 8000
    reload = True
    
    print(f"📍 서버 주소: http://{host}:{port}")
    print(f"📖 API 문서: http://{host}:{port}/docs")
    print(f"🔍 ReDoc 문서: http://{host}:{port}/redoc")
    print(f"❤️  헬스체크: http://{host}:{port}/health")
    print("=" * 50)
    
    try:
        # uvicorn 서버 실행
        uvicorn.run(
            "app.main:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 서버가 중지되었습니다.")
    except Exception as e:
        print(f"❌ 서버 실행 중 오류 발생: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_server()
