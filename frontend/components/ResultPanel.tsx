import PatentCard from "./PatentCard";
import RiskBadge from "./RiskBadge";

type Citation = {
  patent_id: string;
  reason: string;
};

type Patent = {
  id: string;
  title: string;
  abstract: string;
  score: number;
  source_url?: string;
};

type ElementComparison = {
  element: string;
  matched_patent_id: string;
  overlap: "High" | "Medium" | "Low" | string;
  reason: string;
};

type EvidenceRow = {
  patent_id: string;
  matched_terms: string[];
  overlap: "High" | "Medium" | "Low" | string;
  reason: string;
};

type Analysis = {
  summary: string;
  similarities: string[];
  differences: string[];
  risk: string;
  confidence: number;
  citations: Citation[];
  element_comparison: ElementComparison[];
  evidence: EvidenceRow[];
};

type Result = {
  similar_patents: Patent[];
  analysis: Analysis;
};

type Props = {
  result: Result;
};

function OverlapBadge({ overlap }: { overlap: string }) {
  const normalized = overlap.toLowerCase();
  const styles =
    normalized === "high"
      ? "border-rose-400/30 bg-rose-500/10 text-rose-200"
      : normalized === "low"
      ? "border-emerald-400/30 bg-emerald-500/10 text-emerald-200"
      : "border-amber-400/30 bg-amber-500/10 text-amber-200";
  return <span className={`rounded-full border px-2 py-0.5 text-xs ${styles}`}>{overlap}</span>;
}

export default function ResultPanel({ result }: Props) {
  const confidencePercent = Math.round((result.analysis.confidence || 0) * 100);
  const citations = result.analysis.citations || [];
  const elementComparison = result.analysis.element_comparison || [];
  const evidenceRows = result.analysis.evidence || [];
  const citationMap = new Map(citations.map((c) => [c.patent_id, c.reason]));
  const sourceMap = new Map(
    result.similar_patents.map((patent) => [patent.id, patent.source_url || `https://patents.google.com/patent/${patent.id}`])
  );

  return (
    <div className="glass-panel p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-lg font-semibold text-slate-100">Novelty Analysis</h3>
        <RiskBadge risk={result.analysis.risk} />
      </div>

      <div className="mt-4">
        <p className="label">Confidence</p>
        <div className="mt-2 h-2 rounded-full bg-slate-700">
          <div className="h-2 rounded-full bg-cyan-400 transition-all" style={{ width: `${confidencePercent}%` }} />
        </div>
        <p className="mt-1 text-sm text-slate-300">{confidencePercent}% confidence</p>
      </div>

      <div className="mt-5 rounded-xl border border-border bg-panelAlt/60 p-4">
        <p className="label">Summary</p>
        <p className="mt-2 text-sm text-slate-200">{result.analysis.summary}</p>
      </div>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-border bg-panelAlt/60 p-4">
          <p className="label">Similarities</p>
          <ul className="mt-2 space-y-2 text-sm text-slate-200">
            {result.analysis.similarities.map((item) => (
              <li key={item} className="rounded-md border border-border bg-panel/70 px-2 py-1.5">
                {item}
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-border bg-panelAlt/60 p-4">
          <p className="label">Differences</p>
          <ul className="mt-2 space-y-2 text-sm text-slate-200">
            {result.analysis.differences.map((item) => (
              <li key={item} className="rounded-md border border-border bg-panel/70 px-2 py-1.5">
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="mt-5 rounded-xl border border-border bg-panelAlt/60 p-4">
        <p className="label">Citations</p>
        <div className="mt-2 flex flex-wrap gap-2">
          {citations.map((citation) => (
            <span
              key={`${citation.patent_id}-${citation.reason}`}
              className="rounded-full border border-indigo-400/40 bg-indigo-500/10 px-2 py-1 text-xs text-indigo-200"
            >
              {citation.patent_id}
            </span>
          ))}
        </div>
      </div>

      <div className="mt-5 rounded-xl border border-border bg-panelAlt/60 p-4">
        <p className="label">Claim Style Element Comparison</p>
        <div className="mt-3 space-y-3">
          {elementComparison.map((row) => (
            <div key={`${row.element}-${row.matched_patent_id}`} className="rounded-lg border border-border bg-panel/70 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm font-medium text-slate-100">{row.element}</p>
                <OverlapBadge overlap={row.overlap} />
              </div>
              <p className="mt-1 text-xs text-slate-400">Matched patent: {row.matched_patent_id}</p>
              <p className="mt-1 text-sm text-slate-200">{row.reason}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-5 rounded-xl border border-border bg-panelAlt/60 p-4">
        <p className="label">Evidence Table</p>
        <div className="mt-3 space-y-3">
          {evidenceRows.map((row) => (
            <div key={`${row.patent_id}-${row.reason}`} className="rounded-lg border border-border bg-panel/70 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm font-medium text-slate-100">{row.patent_id}</p>
                <OverlapBadge overlap={row.overlap} />
              </div>
              <p className="mt-1 text-xs text-slate-400">
                Matched terms: {row.matched_terms.length ? row.matched_terms.join(", ") : "No direct terms matched"}
              </p>
              <p className="mt-1 text-sm text-slate-200">{row.reason}</p>
              <a
                href={sourceMap.get(row.patent_id) || `https://patents.google.com/patent/${row.patent_id}`}
                target="_blank"
                rel="noreferrer"
                className="mt-2 inline-flex text-sm text-cyan-300 transition hover:text-cyan-200"
              >
                View source
              </a>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-5 space-y-3">
        <p className="label">Similar Patents</p>
        {result.similar_patents.map((patent) => (
          <PatentCard key={patent.id} patent={patent} citationReason={citationMap.get(patent.id)} />
        ))}
      </div>
    </div>
  );
}
