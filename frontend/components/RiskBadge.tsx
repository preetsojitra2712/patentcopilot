type Props = {
  risk: string;
};

export default function RiskBadge({ risk }: Props) {
  const normalized = (risk || "Medium").toLowerCase();
  const styles =
    normalized === "low"
      ? "bg-emerald-500/15 text-emerald-300 border-emerald-400/30"
      : normalized === "high"
      ? "bg-rose-500/15 text-rose-300 border-rose-400/30"
      : "bg-amber-500/15 text-amber-300 border-amber-400/30";

  return (
    <span className={`inline-flex items-center rounded-full border px-3 py-1 text-sm font-medium ${styles}`}>
      {normalized === "low" ? "Low" : normalized === "high" ? "High" : "Medium"} Risk
    </span>
  );
}
