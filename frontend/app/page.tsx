"use client";

import { FormEvent, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

type ResearchResult = {
  report: string;
  feedback: string;
  search_results: string;
  scrapped_content: string;
};

const API_URL = process.env.NEXT_PUBLIC_RESEARCH_API_URL ?? "http://localhost:8000";

export default function Home() {
  const [topic, setTopic] = useState("");
  const [result, setResult] = useState<ResearchResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submitResearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleanTopic = topic.trim();
    if (cleanTopic.length < 3 || busy) return;

    setBusy(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch(`${API_URL}/research`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: cleanTopic }),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.detail || "Research could not be completed.");
      setResult(payload);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#top" aria-label="Fieldnotes home">
          <span className="brand-mark">F</span>
          <span>fieldnotes<span className="brand-dot">.</span></span>
        </a>
        <div className="topbar-note"><span className="status-dot" /> Local research workspace</div>
      </header>

      <section className="intro" id="top">
        <div className="eyebrow"><span className="eyebrow-line" /> A small research desk</div>
        <h1>Good research starts<br />with a <em>better question.</em></h1>
        <p className="intro-copy">Give the agents a topic. They’ll search, read, write, and review it — in one pass.</p>

        <form className="search-card" onSubmit={submitResearch}>
          <label htmlFor="topic">What are you curious about?</label>
          <div className="input-row">
            <input
              id="topic"
              value={topic}
              onChange={(event) => setTopic(event.target.value)}
              placeholder="e.g. How heat pumps are changing home energy"
              maxLength={500}
              required
              minLength={3}
              disabled={busy}
            />
            <button type="submit" disabled={busy || topic.trim().length < 3}>
              {busy ? <><span className="spinner" /> Working</> : <>Start research <span aria-hidden="true">↗</span></>}
            </button>
          </div>
          <div className="form-foot"><span>Be specific for a sharper report.</span><span>{topic.length}/500</span></div>
        </form>

        <div className="flow" aria-label="Research steps">
          {["Search", "Read", "Write", "Review"].map((step, index) => (
            <div className="flow-step" key={step}>
              <span className="step-number">0{index + 1}</span><span>{step}</span>
              {index < 3 && <span className="step-arrow" aria-hidden="true">→</span>}
            </div>
          ))}
        </div>
      </section>

      {busy && <div className="working-note"><span className="pulse" /> The agents are at work. This can take a minute or two.</div>}
      {error && <div className="error-box" role="alert"><strong>Research stopped.</strong><span>{error}</span><small>Check that the API is running and your service keys are configured.</small></div>}

      {result && <section className="results" aria-live="polite">
        <div className="result-heading">
          <div><div className="eyebrow"><span className="eyebrow-line" /> Research complete</div><h2>{topic.trim()}</h2></div>
          <button className="text-button" onClick={() => { setResult(null); setError(""); }} type="button">New topic <span>＋</span></button>
        </div>

        <article className="report-card">
          <div className="card-heading"><div><span className="card-kicker">01 / Report</span><h3>The research brief</h3></div><span className="card-icon">✳</span></div>
          <div className="prose markdown-body">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{result.report}</ReactMarkdown>
          </div>
        </article>

        <details className="review-card">
          <summary><span><span className="card-kicker">02 / Critic</span><strong>Review and suggestions</strong></span><span className="details-toggle">＋</span></summary>
          <div className="detail-content">{result.feedback}</div>
        </details>

        <details className="sources-card">
          <summary><span><span className="card-kicker">03 / Working notes</span><strong>Search results and scraped content</strong></span><span className="details-toggle">＋</span></summary>
          <div className="detail-content">
            <h4>Search results</h4><pre>{result.search_results}</pre>
            <h4>Scraped content</h4><pre>{result.scrapped_content}</pre>
          </div>
        </details>
        <p className="session-note">This report lives in this tab until you refresh or start another topic.</p>
      </section>}

      <footer className="footer"><span>Built to learn how agents work together.</span><span>Search → Reader → Writer → Critic</span></footer>
    </main>
  );
}
