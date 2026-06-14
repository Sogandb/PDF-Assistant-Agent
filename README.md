# PDF Assistant Full-Stack

**Author:** Sogand Bagheri  
**Stack:** Flask (Python 3.11) + Next.js 16  
**AI Provider:** Google Gemini (gemini-2.5-flash) — Recommended

---

## Prerequisites

Before running the project, make sure you have these installed:

- Python 3.11
- Node.js 18+
- npm
- A Google Gemini API key (get one at https://aistudio.google.com)
- Optional: A Groq API key if you want to use Groq instead

---

## Project Structure

```
PDF_Assistant/
├── backend/
│   ├── app.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── upload.py
│   │   └── chat.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agents.py
│   │   ├── pdf_processor.py
│   │   └── tools.py
│   ├── storage/
│   │   ├── uploads/
│   │   └── extracted_images/
│   ├── requirements.txt
│   └── .env
│
└── frontend/
    ├── app/
    │   ├── page.tsx
    │   └── components/
    │       ├── PDFUploader.tsx
    │       ├── ChatBox.tsx
    │       ├── MessageBubble.tsx
    │       └── StatusBar.tsx
    ├── lib/
    │   └── api.ts
    ├── types/
    │   └── index.ts
    └── next.config.ts
```

---

## Setup — Step by Step

### Step 1 — Clone or open the project

```bash
cd PDF_Assistant
```

---

### Step 2 — Configure environment variables

Open `backend/.env` and fill in your API keys:

```
GOOGLE_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
AI_PROVIDER=gemini
MAX_UPLOAD_SIZE_MB=10
```

**Important notes:**
- No spaces around `=` signs
- No quotes around values
- No comments on the same line as a value
- `AI_PROVIDER` must be exactly `gemini` or `groq`


## Switching Between Gemini and Groq

Edit `backend/.env`:

# To use Gemini (Recommended)
AI_PROVIDER=gemini

# To use Groq
AI_PROVIDER=groq

Restart Flask after every change. No frontend changes needed.

**Why Gemini is recommended for this project:**
The prompts in this project have been significantly improved with advanced
engineering techniques — Chain-of-Thought reasoning, adversarial reflection,
evidence hierarchy, and structured analytical frameworks. These improvements
make each API call substantially larger in token count.

As a result, Groq's context window (131,000 tokens) is often not large enough
to handle medium to large PDF files when combined with the full prompt
architecture. Gemini's context window (1,000,000 tokens) handles this
comfortably.

If you still want to use Groq, limit the number of images processed by setting
MAX_IMAGES = 3 in backend/core/agents.py and use only small PDF files
(under 20 pages with few images).

---

### Step 3 — Install backend dependencies

```bash
cd backend
python3.11 -m pip install -r requirements.txt
```

If you get a timeout error, make sure your VPN is on and retry.

---

### Step 4 — Install frontend dependencies

Open a new terminal:

```bash
cd PDF_Assistant/frontend
npm install
```

---

### Step 5 — Verify next.config.ts

Open `frontend/next.config.ts` and make sure it looks exactly like this:

```typescript
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://127.0.0.1:5000/api/:path*",
      },
    ];
  },
};

export default nextConfig;
```

**Important:** Use `127.0.0.1` not `localhost` — this prevents DNS resolution issues.

---

### Step 6 — Verify api.ts

Open `frontend/lib/api.ts` and make sure the first line is:

```typescript
const API_BASE = "/api";
```

Not `http://127.0.0.1:5000/api` — that would bypass the proxy.

---

## Running the Project

You need **two terminals open at the same time.**

**Terminal 1 — Start the backend:**

```bash
cd PDF_Assistant/backend
python3.11 app.py
```

Expected output:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
 * Debugger is active!
```

**Terminal 2 — Start the frontend:**

```bash
cd PDF_Assistant/frontend
npm run dev
```

Expected output:
```
▲ Next.js 16
- Local: http://localhost:3000
✓ Ready in 500ms
```

---

## Using the App

1. Open `http://localhost:3000` in your browser
2. Upload a PDF by dragging and dropping or clicking **browse**
3. Wait for processing — you will see page count and image count when done
4. Ask a question by:
   - Clicking one of the three suggested questions
   - Or typing your own question and pressing **Enter** or **Send**
5. The timer shows how long the AI is thinking
6. After the answer arrives, the total processing time appears below the message
7. To upload a different PDF, click **Upload a different PDF** at the bottom

---

## Troubleshooting

**Flask won't start — `ModuleNotFoundError: flask`**
```bash
python3.11 -m pip install -r requirements.txt
```
Make sure you're using `python3.11` not `python` or `python3`.

---

**Provider stays on wrong model after changing `.env`**

Check your `backend/.env` file carefully:
- No spaces: `AI_PROVIDER=gemini` ✅ not `AI_PROVIDER = gemini` ❌
- No inline comments: `AI_PROVIDER=gemini` ✅ not `AI_PROVIDER=gemini # switch here` ❌

Then restart Flask with `Ctrl+C` and `python3.11 app.py` again.

---

**Upload fails with `403 Forbidden`**

The Next.js proxy is not routing correctly. Check `frontend/next.config.ts` — the destination must be `http://127.0.0.1:5000/api/:path*`.

Then restart Next.js:
```bash
Ctrl+C
npm run dev
```

---

**Chat returns `500 Internal Server Error`**

Check the Flask terminal — the full error will be printed there. Common causes:
- API key is invalid or quota is exhausted
- PDF is too large for the model's context window
- VPN is off and cannot reach the AI provider

---

**Session expired after restarting Flask**

Sessions are stored in memory. Every time Flask restarts, all sessions are lost. Simply upload your PDF again.

---

**`pip install` times out**

Turn on your VPN and retry:
```bash
python3.11 -m pip install -r requirements.txt --timeout 60
```

---

## API Reference

| Method | Endpoint | Input | Success Response |
|---|---|---|---|
| GET | `/api/health` | — | `{ "error": false, "data": { "status": "ok" } }` |
| POST | `/api/upload` | `multipart/form-data` — `file: PDF` | `{ "error": false, "data": { "session_id", "filename", "page_count", "image_count" } }` |
| POST | `/api/chat` | `JSON` — `{ "session_id", "question" }` | `{ "error": false, "data": { "question", "answer" } }` |

All error responses follow this format:
```json
{
  "error": true,
  "message": "Human-readable explanation",
  "code": "MACHINE_READABLE_CODE"
}
```

---

## AI Pipeline

```
User Question
      ↓
   Planner
   ↙      ↘  (parallel — ThreadPoolExecutor)
Text Agent  Image Agent
   ↘      ↙
 Answer Agent  ←  Evidence hierarchy: text > visual > inference
      ↓
 Reflection    ←  Adversarial critic rewrites the draft
      ↓
Final Answer
```

Each question triggers 3 API calls to the AI provider. Expected response time is 60–120 seconds depending on PDF size, number of images, internet speed, and provider.

---

## Switching Between Gemini and Groq

Edit `backend/.env`:

```
# To use Gemini
AI_PROVIDER=gemini

# To use Groq
AI_PROVIDER=groq
```

Restart Flask after every change. No frontend changes needed.

**Note:** Groq has a smaller context window than Gemini. If your PDF is large or has many images, Groq may return a `request too large` error.

