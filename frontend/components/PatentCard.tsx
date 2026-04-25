"use client";

import { ChevronDown, FileText } from "lucide-react";
import { useState } from "react";

type Patent = {
  id: string;
  title: string;
  abstract: string;
  score: number;
  source_url?: string;
};

type Props = {
  patent: Patent;
  citationReason?: string;
};

export default function PatentCard({ patent, citationReason }: Props) {
  const [open, setOpen] = useState(false);

  return (
    <div className="rounded-xl border border-border bg-panelAlt/60 p-4">
      <button
        className="flex w-full items-start justify-between gap-3 text-left"
        onClick={() => setOpen((v) => !v)}
      >
        <div>
          <p className="label">{patent.id}</p>
          <h4 className="mt-1 text-sm font-semibold text-slate-100">{patent.title}</h4>
          <p className="mt-1 text-xs text-cyan-300">Similarity score: {(patent.score * 100).toFixed(1)}%</p>
        </div>
        <ChevronDown className={`mt-1 h-4 w-4 text-slate-400 transition ${open ? "rotate-180" : ""}`} />
      </button>

      {open ? (
        <div className="mt-3 border-t border-border pt-3">
          <div className="mb-2 flex items-center gap-2 text-slate-300">
            <FileText className="h-4 w-4" />
            <p className="text-xs font-mono uppercase tracking-wider">Patent Abstract</p>
          </div>
          <p className="text-sm text-slate-200">{patent.abstract}</p>
          <a
            href={patent.source_url || `https://patents.google.com/patent/${patent.id}`}
            target="_blank"
            rel="noreferrer"
            className="mt-3 inline-flex text-sm text-cyan-300 transition hover:text-cyan-200"
          >
            View source
          </a>
          {citationReason ? (
            <div className="mt-3 rounded-lg border border-indigo-400/30 bg-indigo-500/10 p-2">
              <p className="text-xs font-mono uppercase text-indigo-200">Citation reason</p>
              <p className="mt-1 text-sm text-indigo-100">{citationReason}</p>
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
