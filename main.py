import os
import httpx
from fastapi import FastAPI, Request

app = FastAPI()

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")


@app.post("/")
async def main(request: Request):
    try:
        body = await request.json()
    except Exception:
        return {
            "version": "1.0",
            "response": {
                "text": "Привет! Я готов к работе.",
                "end_session": False,
            },
        }

    user_text = body.get("request", {}).get("original_utterance", "")
    if not user_text.strip():
        user_text = "Привет"

    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.post(
                DEEPSEEK_API_URL,
                headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
                json={
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": user_text}],
                },
            )
            data = response.json()
            answer = data["choices"][0]["message"]["content"]
    except Exception as e:
        answer = "Ошибка при обращении к DeepSeek."

    return {
        "version": body.get("version", "1.0"),
        "session": body.get("session", {}),
        "response": {
            "end_session": False,
            "text": answer,
        },
    }
