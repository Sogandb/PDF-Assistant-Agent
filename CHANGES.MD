PDF Assistant — Delivery Guide
Changes in This Version

1. Fixing Runtime Issues
Initially, the program would not run to completion and produced no output. Three main issues were resolved:
    ∙    gRPC DNS resolver — The core issue causing crashes. The gRPC library by default uses c-ares for DNS resolution, which conflicts with Gemini API in some environments. Fixed by setting GRPC_DNS_RESOLVER=native.
    ∙    Next.js proxy timeout — Next.js disconnects connections after 30 seconds by default. Fixed by setting proxyTimeout: 360000 in next.config.ts.
    ∙    Port 5000 in use — An old Flask instance was still running and occupying the port. Fixed with kill -9.
    
2. Intelligent Image Filtering
Previously, all image objects in the PDF were extracted — including icons, checkmarks, and decorative elements. A multi-stage filtering system was implemented in backend/core/pdf_processor.py:
    ∙    Size filter — Images smaller than 100x100 pixels are removed
    ∙    File size filter — Images smaller than 5KB are removed
    ∙    Aspect ratio filter — Images that are too narrow or too wide are removed
    ∙    Duplicate filter — Images with identical hashes are removed
    ∙    Color filter — Single-color images are flagged as suspicious
Result: In a sample PDF, images were reduced from 123 down to 24.

3. Model-Based Suspicious Image Review (Ready — Currently Disabled)
The code for model-based review of suspicious images is written and available in backend/core/agents.py. This feature sends images that passed the code filter but are still suspicious to the model for a final decision, removing any remaining decorative images. Currently commented out and can be enabled in the future.

Setup on a New System
Prerequisites
    ∙    Python 3.11
    ∙    Node.js 18 or higher
    ∙    VPN with a non-Iranian IP address (required for Gemini API access)
Step 1 — Configure API Keys
Open backend/.env and fill in the following:

GOOGLE_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
AI_PROVIDER=gemini
GRPC_DNS_RESOLVER=native
MAX_UPLOAD_SIZE_MB=10


Get a free Gemini API key at: https://aistudio.google.com/apikey
Step 2 — Install Backend Dependencies

cd backend
pip3 install -r requirements.txt


Step 3 — Install Frontend Dependencies

cd frontend
npm install


Step 4 — Run the App
Terminal 1 — Backend:

cd backend
python3.11 app.py


Terminal 2 — Frontend:

cd frontend
npm run dev


Then open your browser and go to http://localhost:3000.
Common Issue — Port Already in Use
If you see Port 5000 is in use:

lsof -i :5000
kill -9 <PID>


Or change the port in backend/app.py:

app.run(debug=True, port=5001)


And update frontend/next.config.ts accordingly:

destination: "http://127.0.0.1:5001/api/:path*"

