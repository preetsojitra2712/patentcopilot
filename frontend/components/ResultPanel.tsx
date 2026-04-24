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
};

type Analysis = {
  summary: string;
  similarities: string[];
  differences: string[];
  risk: string;
  confidence: number;
  citations: Citation[];
};

type Result = {
  similar_patents: Patent[];
  analysis: Analysis;
};

type Props = {
  result: Result;
};

export default function ResultPanel({ result }: Props) {
  const confidencePercent = Math.round((result.analysis.confidence || 0) * 100);
  const citationMap = new Map(result.analysis.citations.map((c) => [c.patent_id, c.reason]));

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
          {result.analysis.citations.map((citation) => (
            <span
              key={`${citation.patent_id}-${citation.reason}`}
              className="rounded-full border border-indigo-400/40 bg-indigo-500/10 px-2 py-1 text-xs text-indigo-200"
            >
              {citation.patent_id}
            </span>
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
