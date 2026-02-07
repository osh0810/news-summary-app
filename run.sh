#!/bin/bash
cd "$(dirname "$0")"

# 가상환경이 없으면 생성
if [ ! -d ".venv" ]; then
  echo "가상환경 생성 중..."
  python3 -m venv .venv
fi

# 가상환경 활성화 후 실행 (reload 없이 - 일부 환경에서 권한 오류 방지)
source .venv/bin/activate

# 패키지 설치 확인
pip install -q -r requirements.txt

echo "서버 시작: http://localhost:8000"
exec .venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
