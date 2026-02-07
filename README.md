# 오늘의 뉴스 요약 앱

최신 헤드라인 뉴스를 가져와 요약과 함께 보여주는 웹 앱입니다.

## 기능

- **한국 최신 뉴스**: News API를 통해 국내 상위 헤드라인 조회
- **카테고리 필터**: 비즈니스, 기술, 스포츠, 건강 등 카테고리별 필터
- **요약 표시**: 각 기사의 설명(요약)을 2문장 이내로 정리해 표시
- **다크 테마 UI**: 눈이 편한 다크 모드 레이아웃

## 사전 요구사항

- Python 3.10+
- [News API](https://newsapi.org/register) 무료 API 키 (개발용, 회원가입 후 즉시 발급)

## 설치 및 실행

```bash
cd news-summary-app
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

API 키 설정:

```bash
cp .env.example .env
# .env 파일을 열어 NEWS_API_KEY= 발급받은_키 로 수정
```

서버 실행 (아래 둘 중 하나):

**방법 1 – 스크립트로 한 번에 실행 (권장)**

```bash
./run.sh
```

**방법 2 – 수동 실행 (가상환경 활성화 후)**

```bash
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

> ⚠️ Cursor 터미널에서 `uvicorn`만 치면 **시스템에 설치된 uvicorn**이 실행될 수 있어 `ModuleNotFoundError`가 납니다. **`python -m uvicorn ...`** 처럼 반드시 `python -m`으로 실행하세요.  
> `--reload` 사용 시 "Operation not permitted"가 나면 `--reload`를 빼고 실행하거나 `./run.sh`를 쓰세요.

브라우저에서 **http://localhost:8000** 으로 접속합니다.

## 프로젝트 구조

```
news-summary-app/
├── app/
│   └── main.py       # FastAPI 앱, 뉴스 API 연동 및 요약
├── static/
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── .env.example
├── requirements.txt
└── README.md
```

## API

- `GET /api/news?country=kr&category=technology` — 뉴스 목록 (요약 포함)
- `GET /api/categories` — 지원 카테고리 목록

## GitHub에 올리기 (이 폴더만 독립 저장소로)

1. [GitHub](https://github.com/new)에서 **새 저장소** 생성 (이름 예: `news-summary-app`). README, .gitignore 추가하지 않기.
2. 아래 명령을 프로젝트 폴더에서 실행 (`YOUR_USERNAME`, `news-summary-app`를 본인 값으로 바꾸기):

```bash
cd /Users/osh/myWorkspace/news-summary-app
git remote add origin https://github.com/YOUR_USERNAME/news-summary-app.git
git branch -M main
git push -u origin main
```

---

## 배포

아래 플랫폼은 **무료 플랜**으로 배포할 수 있습니다. 저장소를 GitHub에 올린 뒤 연결하면 됩니다.

### 1. Railway (권장)

1. [Railway](https://railway.app) 가입 후 **New Project** → **Deploy from GitHub repo** 선택
2. 이 프로젝트 저장소 연결
3. **Variables** 탭에서 환경 변수 추가: `NEWS_API_KEY` = (발급받은 키)
4. 배포 후 생성된 URL로 접속 (예: `https://xxx.up.railway.app`)

Railway는 `Procfile`과 `requirements.txt`를 자동 인식합니다.

### 2. Render

1. [Render](https://render.com) 가입 후 **New** → **Web Service**
2. GitHub 저장소 연결
3. 설정:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. **Environment**에서 `NEWS_API_KEY` 추가
5. **Create Web Service** 후 URL로 접속 (예: `https://xxx.onrender.com`)

> Render 무료 플랜은 일정 시간 미사용 시 슬립되며, 다음 접속 시 수십 초 걸릴 수 있습니다.

### 3. 공통 사항

- **환경 변수:** 배포 서비스 대시보드에서 `NEWS_API_KEY`를 반드시 설정하세요. `.env` 파일은 보안상 저장소에 올리지 마세요.
- **News API:** 무료 키는 개발/테스트용 제한이 있습니다. 상업·프로덕션 사용 시 [요금제](https://newsapi.org/pricing)를 확인하세요.

---

## 참고

- News API 무료 플랜: 개발용 제한 있음 (예: 로컬/개발 도메인)
- 상업/프로덕션 사용 시 [News API 요금제](https://newsapi.org/pricing) 확인
