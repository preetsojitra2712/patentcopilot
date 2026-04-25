"use client";

import { FileText, Search, Sparkles } from "lucide-react";
import { useMemo, useState } from "react";

import AgentSteps from "@/components/AgentSteps";
import LoadingState from "@/components/LoadingState";
import ResultPanel from "@/components/ResultPanel";

type AgentStep = {
  step: number;
  name: string;
  status: string;
  message: string;
};

type AnalyzeResult = {
  query: {
    keywords: string[];
    domain: string;
    search_query: string;
  };
  agent_steps: AgentStep[];
  similar_patents: {
    id: string;
    title: string;
    abstract: string;
    score: number;
    source_url: string;
  }[];
  analysis: {
    summary: string;
    similarities: string[];
    differences: string[];
    risk: string;
    confidence: number;
    citations: { patent_id: string; reason: string }[];
    element_comparison: {
      element: string;
      matched_patent_id: string;
      overlap: string;
      reason: string;
    }[];
    evidence: {
      patent_id: string;
      matched_terms: string[];
      overlap: string;
      reason: string;
    }[];
  };
};

const samplePrompts = [
  "Wearable glucose monitoring wristband",
  "AI chest X ray triage assistant",
  "Drone based crop disease detection",
  "Edge camera that searches warehouse events",
];

export default function Home() {
  const [invention, setInvention] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<AnalyzeResult | null>(null);

  const apiUrl = useMemo(() => process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000", []);

  const onAnalyze = async () => {
    const trimmed = invention.trim();
    if (!trimmed) {
      setError("Please describe your invention before running analysis.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${apiUrl}/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "abypass-tunnel-reminder": "patentcopilot",
        },
        body: JSON.stringify({ invention: trimmed }),
      });

      if (!response.ok) {
        throw new Error("Backend request failed");
      }

      const data = (await response.json()) as AnalyzeResult;
      setResult(data);
    } catch (_err) {
      setError("Could not analyze invention. Make sure the backend is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-b from-background via-[#0d111b] to-[#0a0f18] px-4 py-8 md:px-8">
      <div className="mx-auto max-w-5xl space-y-6">
        <section className="space-y-3 text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-border bg-panelAlt/50 px-3 py-1 text-xs text-slate-300">
            <Sparkles className="h-3.5 w-3.5 text-cyan-300" />
            Agentic patent search demo
          </div>
          <h1 className="text-3xl font-semibold tracking-tight text-white md:text-5xl">PatentCopilot</h1>
          <p className="mx-auto max-w-2xl text-sm text-slate-300 md:text-base">
            Describe an invention. Get similar patents, citations, and a demo level novelty risk verdict in seconds.
          </p>
          <p className="text-xs text-amber-300">Demo only. Not legal advice.</p>
        </section>

        <section className="glass-panel p-5">
          <div className="inline-flex items-center rounded-full border border-emerald-400/40 bg-emerald-500/10 px-3 py-1 text-xs text-emerald-200">
            Local fallback mode · No paid API key required
          </div>
          <p className="label">Describe your invention</p>
          <textarea
            className="mt-3 min-h-36 w-full rounded-xl border border-border bg-[#0f1420] p-3 text-sm text-slate-100 outline-none ring-cyan-400/40 transition focus:ring"
            placeholder="Describe your invention. Example: A wearable device that uses optical sensors and machine learning to estimate glucose levels in real time."
            value={invention}
            onChange={(e) => setInvention(e.target.value)}
          />
          <div className="mt-3 flex flex-wrap gap-2">
            {samplePrompts.map((sample) => (
              <button
                key={sample}
                className="rounded-full border border-border bg-panelAlt/70 px-3 py-1 text-xs text-slate-300 transition hover:border-cyan-400/40 hover:text-cyan-200"
                onClick={() => setInvention(sample)}
                type="button"
              >
                {sample}
              </button>
            ))}
          </div>
          <button
            className="mt-4 inline-flex items-center gap-2 rounded-xl bg-cyan-500 px-4 py-2 text-sm font-medium text-slate-950 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-60"
            onClick={onAnalyze}
            disabled={loading}
            type="button"
          >
            <Search className="h-4 w-4" />
            {loading ? "Analyzing..." : "Analyze invention"}
          </button>
          {error ? <p className="mt-3 text-sm text-rose-300">{error}</p> : null}
        </section>

        <section className="grid gap-6 lg:grid-cols-[1fr,1.4fr]">
          <div className="space-y-6">
            <AgentSteps steps={result?.agent_steps || []} loading={loading} />
            {loading ? <LoadingState /> : null}
            {result?.query ? (
              <div className="glass-panel p-4">
                <div className="mb-2 flex items-center gap-2">
                  <FileText className="h-4 w-4 text-indigo-300" />
                  <p className="label">Query Output</p>
                </div>
                <p className="text-sm text-slate-300">Domain: {result.query.domain}</p>
                <p className="mt-1 text-sm text-slate-300">Search query: {result.query.search_query}</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  {result.query.keywords.map((keyword) => (
                    <span
                      key={keyword}
                      className="rounded-full border border-border bg-panelAlt/70 px-2 py-1 text-xs text-slate-200"
                    >
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            ) : null}
          </div>

          <div>{result ? <ResultPanel result={result} /> : null}</div>
        </section>
      </div>
    </main>
  );
}
