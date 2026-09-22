import React from "react";
import clsx from "clsx";
import { DataState } from "@/lib/api";

interface TruthBadgeProps {
  state: DataState | string;
  confidence?: number;
  showPercent?: boolean;
  className?: string;
}

export const TruthBadge: React.FC<TruthBadgeProps> = ({
  state,
  confidence,
  showPercent = true,
  className,
}) => {
  const normalized = (state || "UNKNOWN").toUpperCase() as DataState;

  const getStyle = () => {
    switch (normalized) {
      case "LIVE":
        return "bg-emerald-950/70 text-emerald-300 border-emerald-500/40";
      case "OBSERVED":
        return "bg-slate-900/90 text-slate-300 border-slate-700/60";
      case "SYNCHRONIZED":
        return "bg-teal-950/70 text-teal-300 border-teal-500/40";
      case "PREDICTED":
        return "bg-violet-950/70 text-violet-300 border-violet-500/40";
      case "STALE":
        return "bg-amber-950/70 text-amber-300 border-amber-500/40";
      default:
        return "bg-slate-900/80 text-slate-400 border-slate-800";
    }
  };

  const getDotStyle = () => {
    switch (normalized) {
      case "LIVE":
        return "bg-emerald-400 animate-pulse";
      case "OBSERVED":
        return "bg-slate-300";
      case "SYNCHRONIZED":
        return "bg-teal-400";
      case "PREDICTED":
        return "bg-violet-400";
      case "STALE":
        return "bg-amber-400 animate-ping";
      default:
        return "bg-slate-500";
    }
  };

  const getTooltip = () => {
    switch (normalized) {
      case "LIVE":
        return "Direct sensor or real-time telemetry observed within active threshold";
      case "OBSERVED":
        return "Direct observation recorded in spatial database";
      case "SYNCHRONIZED":
        return "Authoritative Arlington open GIS layer synchronized via background worker";
      case "PREDICTED":
        return "Statistical or machine-learning inference (e.g. signal phase timing)";
      case "STALE":
        return "Data exceeds domain freshness TTL - verification recommended";
      default:
        return "Unknown state";
    }
  };

  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-semibold tracking-wider uppercase border backdrop-blur-md cursor-help shadow-sm",
        getStyle(),
        className
      )}
      title={getTooltip()}
    >
      <span className={clsx("w-1.5 h-1.5 rounded-full", getDotStyle())} />
      <span>{normalized}</span>
      {showPercent && confidence !== undefined && (
        <span className="opacity-75 text-[9px] pl-0.5">
          {Math.round(confidence * 100)}%
        </span>
      )}
    </span>
  );
};
