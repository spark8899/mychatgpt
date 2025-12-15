import os
import json
import logging
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from logging.handlers import TimedRotatingFileHandler
from openai import OpenAI

# ---------- 配置 ----------
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("OPENAI_BASE_URL")
MODEL = os.getenv("OPENAI_MODEL")

TOKENS = set(filter(None, os.getenv("ACCESS_TOKENS", "").split(",")))

LOG_DIR = os.getenv("LOG_DIR", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# ---------- 日志 ----------
handler = TimedRotatingFileHandler(
    f"{LOG_DIR}/ai.log",
    when="M",
    interval=5,
    backupCount=5,
    encoding="utf-8"
)

logging.basicConfig(
    level=logging.INFO,
    handlers=[handler],
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("ai")

# ---------- OpenAI Client ----------
client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL
)

# ---------- FastAPI ----------
app = FastAPI()


class ChatReq(BaseModel):
    messages: list


def verify_token(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing token")

    token = authorization.replace("Bearer ", "")
    if token not in TOKENS:
        raise HTTPException(403, "Invalid token")


# ---------- 普通请求 ----------
@app.post("/api/chat")
def chat(req: ChatReq, _: str = Depends(verify_token)):
    logger.info(f"REQ: {req.messages[-1]}")

    resp = client.chat.completions.create(
        model=MODEL,
        messages=req.messages
    )

    content = resp.choices[0].message.content
    logger.info(f"RESP: {content[:100]}")

    return {"reply": content}


# ---------- 流式请求 ----------
@app.post("/api/chat/stream")
def chat_stream(req: ChatReq, _: str = Depends(verify_token)):

    def event_stream():
        logger.info(f"STREAM REQ: {req.messages[-1]}")

        stream = client.chat.completions.create(
            model=MODEL,
            messages=req.messages,
            stream=True
        )

        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.get("content"):
                yield f"data: {json.dumps(delta['content'])}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream"
    )

