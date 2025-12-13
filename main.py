"""
为了绕过灰机Wiki的 Cloudflare 防护以搭配 WikiText 插件，需要利用 Flaresolverr 跳过 Cloudflare 防护
"""
from functools import partial
from fastapi import FastAPI, Request, Response
import aiohttp
import urllib.parse
from lxml import html
import magic

WIKI_HOST = "luoxiaohei.huijiwiki.com" # 要编辑的 Wiki 域名
FLARESOLVERR_HOST = "localhost" # Flaresolverr 主机名
FLARESOLVERR_PORT = 8191 # Flaresolverr 端口号，默认 8191
FLARESOLVERR_SESSION = "huiji-helper" # Flaresolverr 会话名

flaresolverr_header = {
    "Content-Type": "application/json"
}
flaresolver_url = f"http://{FLARESOLVERR_HOST}:{FLARESOLVERR_PORT}/v1"
flaresolver_initialized = False

app = FastAPI()

def unwrap_html(response: str) -> str:
    # FlareSolverr 使用了 Chromium 来进行请求，会给 JSON 响应包一层 HTML ，需要解包
    doc = html.fromstring(response)
    body = doc.xpath("body")[0]
    print([*body])
    if 0 < len([*body]) <= 2 and body[0].tag == "pre":
        response = body[0].text_content()
        print("HIT!")
    return response


@app.get("/{path:path}")
async def get(request: Request, path: str) -> Response:
    """
    接受任意查询，并转发给 Flaresolverr ，将得到的响应返回
    """
    global flaresolver_initialized
    async with aiohttp.ClientSession() as session:
        post = partial(session.post, url=flaresolver_url, headers=flaresolverr_header)
        if not flaresolver_initialized:
            try:
                async with post(json={"cmd": "sessions.list"}) as resp:
                    sessions = (await resp.json())["sessions"]
                    if FLARESOLVERR_SESSION not in sessions:
                        await post(json={"cmd": "sessions.create", "session": FLARESOLVERR_SESSION})
            except aiohttp.ClientConnectionError:
                print("Flaresolverr 未启动，请先启动 Flaresolverr")
                exit(1)
            flaresolver_initialized = True
        
        query_params = {**request.query_params}
        query_params_str = urllib.parse.urlencode(query_params)
        full_url = f"https://{WIKI_HOST}/{path}?{query_params_str}"
        print(full_url)
        
        async with post(json={
                "cmd": "request.get",
                "url": full_url,
                "session": FLARESOLVERR_SESSION,
                "maxTimeout": 60000
            }) as resp:
            response = (await resp.json())["solution"]["response"]
    response = unwrap_html(response)
    return Response(content=response, media_type=magic.Magic(mime=True).from_buffer(response))

@app.post("/{path:path}")
async def post_api(request: Request, path: str) -> Response:
    """
    接受任意查询，并转发给 Flaresolverr ，将得到的响应返回
    """
    global flaresolver_initialized
    async with aiohttp.ClientSession() as session:
        post = partial(session.post, url=flaresolver_url, headers=flaresolverr_header)
        if not flaresolver_initialized:
            try:
                async with post(json={"cmd": "sessions.list"}) as resp:
                    sessions = (await resp.json())["sessions"]
                    if FLARESOLVERR_SESSION not in sessions:
                        await post(json={"cmd": "sessions.create", "session": FLARESOLVERR_SESSION})
            except aiohttp.ClientConnectionError:
                print("Flaresolverr 未启动，请先启动 Flaresolverr")
                exit(1)
            flaresolver_initialized = True
        
        query_params = {**request.query_params}
        query_params_str = urllib.parse.urlencode(query_params)
        full_url = f"https://{WIKI_HOST}/{path}?{query_params_str}"
        print(full_url)
        
        async with post(json={
                "cmd": "request.post",
                "url": full_url,
                "session": FLARESOLVERR_SESSION,
                "maxTimeout": 60000,
                "postData": (await request.body()).decode("utf-8")
            }) as resp:
            response = (await resp.json())["solution"]["response"]
    response = unwrap_html(response)
    return Response(content=response, media_type=magic.Magic(mime=True).from_buffer(response))

async def before_exit():
    """
    在退出前，删除 Flaresolverr 会话
    """
    async with aiohttp.ClientSession() as session:
        async with session.post(
            url=flaresolver_url,
            headers=flaresolverr_header,
            json={"cmd": "sessions.destroy", "session": FLARESOLVERR_SESSION}
        ) as resp:
            print(await resp.json())

if __name__ == "__main__":
    import uvicorn, asyncio

    try:
        uvicorn.run(app, host="0.0.0.0", port=8000)
    finally:
        # 在退出前，删除 Flaresolverr 会话
        if flaresolver_initialized:
            asyncio.run(before_exit())
