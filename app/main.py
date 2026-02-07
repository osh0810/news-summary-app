"""
최근 뉴스 요약 앱 - FastAPI 백엔드
"""
import os

from dotenv import load_dotenv
load_dotenv()
from datetime import datetime

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI(title="뉴스 요약", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-News-Country"],
)

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
NEWS_API_BASE = "https://newsapi.org/v2"


class NewsItem(BaseModel):
    title: str
    summary: str
    source: str
    url: str
    published_at: str
    image_url: str | None


def summarize_text(text: str, max_sentences: int = 2) -> str:
    """간단한 추출 요약: 앞부분 문장만 사용"""
    if not text or len(text.strip()) < 50:
        return text or "요약 없음"
    sentences = text.replace("...", ".").split(".")
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    return ". ".join(sentences[:max_sentences]) + ("." if sentences else "")


@app.get("/api/news", response_model=list[NewsItem])
async def get_news(country: str = "kr", category: str | None = None):
    """최근 헤드라인 뉴스를 가져와 요약과 함께 반환"""
    if not NEWS_API_KEY or NEWS_API_KEY == "your_api_key_here":
        raise HTTPException(
            status_code=503,
            detail="NEWS_API_KEY를 .env에 설정해주세요. https://newsapi.org/register 에서 무료 발급 가능합니다.",
        )

    params = {
        "apiKey": NEWS_API_KEY,
        "country": country,
        "pageSize": 20,
    }
    if category:
        params["category"] = category

    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(f"{NEWS_API_BASE}/top-headlines", params=params, timeout=10.0)
            r.raise_for_status()
            data = r.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail="뉴스 API 오류")
        except Exception as e:
            raise HTTPException(status_code=503, detail=str(e))

    if data.get("status") != "ok":
        raise HTTPException(status_code=503, detail=data.get("message", "뉴스 조회 실패"))

    articles = data.get("articles", [])
    used_country = country

    # 무료 플랜 등으로 한국 뉴스가 비어 있으면 미국 헤드라인으로 폴백
    if not articles and country == "kr":
        fallback_params = {"apiKey": NEWS_API_KEY, "country": "us", "pageSize": 20}
        if category:
            fallback_params["category"] = category
        async with httpx.AsyncClient() as client:
            try:
                r2 = await client.get(f"{NEWS_API_BASE}/top-headlines", params=fallback_params, timeout=10.0)
                if r2.status_code == 200:
                    data2 = r2.json()
                    if data2.get("status") == "ok" and data2.get("articles"):
                        articles = data2["articles"]
                        used_country = "us"
            except Exception:
                pass

    result = []

    for a in articles:
        title = a.get("title") or "(제목 없음)"
        desc = a.get("description") or a.get("content") or ""
        summary = summarize_text(desc, max_sentences=2) if desc else "요약 없음"
        published = a.get("publishedAt") or ""
        try:
            dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
            published = dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            pass

        result.append(
            NewsItem(
                title=title,
                summary=summary,
                source=a.get("source", {}).get("name", "Unknown"),
                url=a.get("url") or "#",
                published_at=published,
                image_url=a.get("urlToImage"),
            )
        )

    # 폴백 사용 시 헤더로 알려서 프론트에서 안내 문구 표시 가능
    if used_country == "us" and country == "kr":
        return JSONResponse(
            content=[item.model_dump() for item in result],
            headers={"X-News-Country": "us"},
        )
    return result


@app.get("/api/categories")
async def get_categories():
    """지원 카테고리 목록"""
    return {
        "categories": [
            "business",
            "entertainment",
            "general",
            "health",
            "science",
            "sports",
            "technology",
        ]
    }


@app.get("/")
async def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "..", "static", "index.html"))


# static 파일 서빙 (main.py 기준 상대 경로)
static_path = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.isdir(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")
