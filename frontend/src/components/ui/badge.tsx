import clsx from "clsx";

const palette: Record<string, string> = {
  low: "bg-emerald-100 text-emerald-800",
  medium: "bg-amber-100 text-amber-800",
  high: "bg-orange-100 text-orange-800",
  critical: "bg-red-100 text-red-800",
  backlog: "bg-slate-100 text-slate-700",
  todo: "bg-sky-100 text-sky-800",
  in_progress: "bg-indigo-100 text-indigo-800",
  in_review: "bg-purple-100 text-purple-800",
  done: "bg-emerald-100 text-emerald-800",
  open: "bg-red-100 text-red-800",
  mitigated: "bg-emerald-100 text-emerald-800",
  closed: "bg-slate-100 text-slate-700",
};

export function Badge({ children, tone }: { children: React.ReactNode; tone?: string }) {
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium capitalize",
        (tone && palette[tone]) || "bg-slate-100 text-slate-700"
      )}
    >
      {children}
    </span>
  );
}
