# Research agents

A small web interface for the existing search → reader → writer → critic pipeline.
The Python pipeline stays in place; FastAPI exposes it to the Next.js app.

## Run locally

1. Keep `TAVILY_API_KEY` and `GROQ_API_KEY` in the root `.env` file.
2. In the project root, start the API with the project environment:

   ```bash
   source .venv/bin/activate
   uvicorn api:app --reload
   ```

3. In another terminal:

   ```bash
   cd frontend
   cp .env.example .env.local
   npm install
   npm run dev
   ```

4. Open http://localhost:3000.

The report is held in page state, so it disappears on refresh. The API runs the
existing pipeline synchronously; the browser waits for the full research run to
finish before showing the report.
