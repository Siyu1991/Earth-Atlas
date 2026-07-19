from fastapi import APIRouter, Query
from fastapi.responses import Response
import httpx
from urllib.parse import urlparse

router = APIRouter(prefix="/image-proxy", tags=["Image Proxy"])

ALLOWED_HOSTS = [
    "bkimg.cdn.bcebos.com",
    "baike.baidu.com",
    "upload.wikimedia.org",
    "img.alicdn.com",
]

@router.get("")
async def proxy_image(url: str = Query(..., description="Image URL to proxy")):
    parsed = urlparse(url)
    if parsed.hostname not in ALLOWED_HOSTS:
        return Response(content="Domain not allowed", status_code=403)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://baike.baidu.com/",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
    }
    
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                content_type = resp.headers.get("content-type", "image/jpeg")
                return Response(
                    content=resp.content,
                    media_type=content_type,
                    headers={"Cache-Control": "public, max-age=86400"}
                )
            return Response(content=f"Upstream error: {resp.status_code}", status_code=502)
    except Exception as e:
        return Response(content=f"Proxy error: {str(e)}", status_code=500)
