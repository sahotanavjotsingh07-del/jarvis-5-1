import os, platform, subprocess, webbrowser
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env")
ACCESS_TOKEN = os.getenv("JARVIS_ACCESS_TOKEN", "").strip()
API_KEY = os.getenv("JARVIS_API_KEY", "").strip()
MODEL = os.getenv("JARVIS_MODEL", "gpt-4o-mini").strip()
BASE_URL = os.getenv("JARVIS_BASE_URL", "https://api.openai.com/v1").rstrip("/")

app = FastAPI(title="JARVIS Personal AI")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")

class ChatRequest(BaseModel):
    message: str
    mode: str = "auto"  # auto, online, offline

class CommandRequest(BaseModel):
    command: str

def require_auth(authorization: Optional[str]):
    if not ACCESS_TOKEN:
        raise HTTPException(503, "Set JARVIS_ACCESS_TOKEN in your .env file, then restart JARVIS.")
    expected = "Bearer " + ACCESS_TOKEN
    if not authorization or authorization != expected:
        raise HTTPException(401, "Device not paired. Enter the access token shown in your .env file.")

def offline_reply(message: str) -> str:
    q = message.lower().strip()
    now = datetime.now()
    if any(x in q for x in ["hello", "hi", "hey", "नमस्ते", "हेलो"]):
        return "Hello! I am JARVIS. Online AI is not active, but my offline tools are ready."
    if "time" in q or "समय" in q or "टाइम" in q:
        return "The current laptop time is " + now.strftime("%I:%M %p") + "."
    if "date" in q or "तारीख" in q or "आज की डेट" in q:
        return "Today is " + now.strftime("%A, %d %B %Y") + "."
    if any(x in q for x in ["help", "मदद"]):
        return ("Offline mode supports basic greetings, date/time, and approved laptop actions. "
                "For general knowledge and longer answers, switch to Online mode and configure an API key.")
    return ("I am in Offline mode, so I cannot answer general questions without a local language model. "
            "I can still tell the date/time and perform the approved laptop actions. "
            "Connect the internet and configure JARVIS_API_KEY for full AI answers.")

def ask_online(message: str) -> str:
    if not API_KEY:
        raise RuntimeError("Online AI key not configured. Add JARVIS_API_KEY to .env and restart.")
    # OpenAI-compatible Chat Completions API; key stays on the laptop, never in the browser.
    import json, urllib.request, urllib.error
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": (
                "You are JARVIS, a helpful personal assistant. Reply clearly and naturally. "
                "Understand English and Hindi; answer in the language the user uses. "
                "Do not claim to have performed actions unless the app confirms them."
            )},
            {"role": "user", "content": message}
        ],
        "temperature": 0.7
    }
    req = urllib.request.Request(
        BASE_URL + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": "Bearer " + API_KEY,
                 "Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Online AI request failed (HTTP {e.code}): {detail}")
    except Exception as e:
        raise RuntimeError("Online AI connection failed: " + str(e))

def run_safe_command(command: str) -> str:
    q = command.lower().strip()
    system = platform.system().lower()
    if q in ["time", "what time is it", "समय बताओ"]:
        return datetime.now().strftime("It is %I:%M %p.")
    if q in ["date", "today's date", "तारीख बताओ"]:
        return datetime.now().strftime("Today is %A, %d %B %Y.")
    if system == "windows":
        allowed = {
            "open calculator": ["calc.exe"],
            "calculator खोलो": ["calc.exe"],
            "open notepad": ["notepad.exe"],
            "notepad खोलो": ["notepad.exe"],
            "open paint": ["mspaint.exe"],
        }
        if q in allowed:
            subprocess.Popen(allowed[q], shell=False)
            return "Done. I opened " + q.replace("open ", "").replace(" खोलो", "") + "."
        if q in ["open browser", "browser खोलो"]:
            webbrowser.open("https://www.google.com")
            return "Done. I opened the browser."
    elif system == "darwin":
        allowed = {"open calculator": ["open", "-a", "Calculator"],
                   "open text editor": ["open", "-a", "TextEdit"]}
        if q in allowed:
            subprocess.Popen(allowed[q], shell=False)
            return "Done."
    else:
        allowed = {"open calculator": ["gnome-calculator"],
                   "open text editor": ["gedit"]}
        if q in allowed:
            subprocess.Popen(allowed[q], shell=False)
            return "Done."
    return ("That command is not on JARVIS's safe allowlist. Supported examples: "
            "'open calculator', 'open notepad', 'open paint', 'open browser'.")

@app.get("/")
def home():
    return FileResponse(APP_DIR / "static" / "index.html")

@app.get("/api/status")
def status(authorization: Optional[str] = Header(default=None)):
    require_auth(authorization)
    return {"online_configured": bool(API_KEY), "model": MODEL,
            "platform": platform.system(), "assistant": "JARVIS"}

@app.post("/api/chat")
def chat(req: ChatRequest, authorization: Optional[str] = Header(default=None)):
    require_auth(authorization)
    msg = req.message.strip()
    if not msg:
        raise HTTPException(400, "Please enter a message.")
    mode = req.mode.lower()
    if mode == "offline":
        return {"reply": offline_reply(msg), "mode": "offline"}
    if mode == "online":
        try:
            return {"reply": ask_online(msg), "mode": "online"}
        except Exception as e:
            raise HTTPException(502, str(e))
    # Auto: prefer online; fall back to offline if unavailable.
    if API_KEY:
        try:
            return {"reply": ask_online(msg), "mode": "online"}
        except Exception as e:
            return {"reply": offline_reply(msg) + "\n\nOnline AI issue: " + str(e), "mode": "offline"}
    return {"reply": offline_reply(msg), "mode": "offline"}

@app.post("/api/command")
def command(req: CommandRequest, authorization: Optional[str] = Header(default=None)):
    require_auth(authorization)
    try:
        return {"result": run_safe_command(req.command)}
    except Exception as e:
        raise HTTPException(500, "Command could not be completed: " + str(e))
