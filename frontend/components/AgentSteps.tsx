"use client";

import { Brain, Search, ShieldAlert, Sparkles } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

type Step = {
  step: number;
  name: string;
  status: string;
  message: string;
};

type Props = {
  steps: Step[];
  loading: boolean;
};

const loadingSteps = [
  "Understanding invention...",
  "Extracting patent search keywords...",
  "Searching local patent vector index...",
  "Comparing claims and abstracts...",
  "Generating novelty risk verdict...",
];

export default function AgentSteps({ steps, loading }: Props) {
  const [activeLoadingStep, setActiveLoadingStep] = useState(0);

  useEffect(() => {
    if (!loading) {
      setActiveLoadingStep(0);
      return;
    }
    const id = setInterval(() => {
      setActiveLoadingStep((prev) => (prev + 1) % loadingSteps.length);
    }, 900);
    return () => clearInterval(id);
  }, [loading]);

  const icon = useMemo(() => {
    if (loading) return <Sparkles className="h-4 w-4 text-cyan-300" />;
    return <Brain className="h-4 w-4 text-indigo-300" />;
  }, [loading]);

  return (
    <div className="glass-panel p-4">
      <div className="mb-3 flex items-center gap-2">
        {icon}
        <p className="label">Agent Workflow</p>
      </div>

      {loading ? (
        <ul className="space-y-2 text-sm text-slate-200">
          {loadingSteps.map((message, idx) => (
            <li
              key={message}
              className={`rounded-lg border px-3 py-2 transition ${
                idx === activeLoadingStep
                  ? "border-cyan-400/50 bg-cyan-500/10 text-cyan-100"
                  : "border-border bg-panelAlt/50 text-slate-300"
              }`}
            >
              <span className="mr-2 inline-flex animate-pulse">
                {idx % 3 === 0 ? <Search className="h-4 w-4" /> : idx % 3 === 1 ? <Brain className="h-4 w-4" /> : <ShieldAlert className="h-4 w-4" />}
              </span>
              {message}
            </li>
          ))}
        </ul>
      ) : (
        <ul className="space-y-2">
          {steps.map((step) => (
            <li key={step.step} className="rounded-lg border border-border bg-panelAlt/60 px-3 py-2">
              <div className="flex items-center justify-between gap-3">
                <span className="font-mono text-xs text-slate-300">{step.name}</span>
                <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 text-xs text-emerald-300">
                  {step.status}
                </span>
              </div>
              <p className="mt-1 text-sm text-slate-200">{step.message}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
