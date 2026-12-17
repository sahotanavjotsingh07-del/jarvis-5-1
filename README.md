# JARVIS AI — Windows laptop + Android phone

This starter project runs the JARVIS server on your Windows 11 laptop. Your Android phone connects to it in Chrome while both devices are on the same Wi-Fi. The API key stays on the laptop.

## What works
- Chat UI with English/Hindi text.
- Online AI through an OpenAI-compatible Chat Completions API.
- Offline built-in tools for greetings, date/time, and approved commands.
- Browser text-to-speech; microphone input if supported by your browser.
- Safe, fixed allowlist of laptop actions: calculator, Notepad, Paint, browser (Windows).
- Access-token pairing for the phone and browser.

## 1. Install on Windows 11
1. Install Python 3.11 or newer from https://www.python.org/downloads/windows/ . During installation, enable **Add Python to PATH**.
2. Extract this ZIP to a folder such as `C:\\JARVIS_AI`.
3. Copy `.env.example` to a new file named `.env`.
4. Edit `.env` and set `JARVIS_ACCESS_TOKEN` to a long private random string. Do not share it.
5. For online AI, put your API key after `JARVIS_API_KEY=`. Leave it blank to use offline tools only. Never put the key in the web page or share it with anyone.
6. Double-click `start_windows.bat`. Wait until Uvicorn says it is running on `http://0.0.0.0:8000`.
7. On the laptop, open http://127.0.0.1:8000 .

## 2. Connect Android
1. Connect the phone and laptop to the same trusted Wi-Fi.
2. On Windows, open Command Prompt and run `ipconfig`. Find the **IPv4 Address** under your active Wi-Fi adapter (for example `192.168.1.25`).
3. On Android Chrome, visit `http://LAPTOP-IP:8000` (replace with the actual address, e.g. `http://192.168.1.25:8000`).
4. Enter the same `JARVIS_ACCESS_TOKEN` value from `.env`, then tap **Pair device** and **Check status**.
5. In Chrome's menu, choose **Add to Home screen** if you want an app-like shortcut.

If Windows Firewall asks, allow Python/Uvicorn on **Private networks only**. Do not expose port 8000 to the public internet or router port forwarding.

## 3. Online and offline modes
- **Auto**: tries online AI first; if the key/network/API fails, it falls back to offline tools and shows the reason.
- **Online AI**: requires a valid API key, an account with API access/credits, and internet.
- **Offline tools**: does not use the internet for answers; it has a small set of built-in responses and approved local commands. It is not a full offline language model.
- `JARVIS_MODEL` can be changed to a model supported by your API provider.
- For an OpenAI-compatible provider, set `JARVIS_BASE_URL` to its API base URL and use its key/model. Keep the key private.

After changing `.env`, stop the server with Ctrl+C and run `start_windows.bat` again.

## 4. Troubleshooting
- **Online AI key not configured**: confirm `.env` is in the same folder as `app.py`, the line is `JARVIS_API_KEY=your_key` with no extra quotes, and restart the server.
- **401 / Device not paired**: re-enter the exact `JARVIS_ACCESS_TOKEN` and tap Pair device.
- **Phone cannot open the page**: check same Wi-Fi, laptop IPv4 address, server still running, and allow Python on Private networks in Windows Firewall.
- **Module not found**: run `start_windows.bat` again; it installs `requirements.txt` automatically.
- **Voice button unavailable**: use a recent Chrome browser; speech recognition support varies. Text chat still works.

## Security notes
- Treat the access token like a password. Anyone who has it and can reach your server can use the assistant.
- Use only a trusted private Wi-Fi network. Do not use public Wi-Fi for laptop control.
- This starter deliberately does not run arbitrary terminal commands, scripts, shutdown, file deletion, or other unrestricted system actions.
- The browser voice recognition feature may send audio to the browser provider for transcription. Use text input if you do not want that.
