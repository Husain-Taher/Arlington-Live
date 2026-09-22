import React from "react";
import { LiveDataEnvelope, SignalValue } from "@/lib/api";
import { TruthBadge } from "../ui/TruthBadge";
import { Radio } from "lucide-react";
import clsx from "clsx";

interface SignalApproachCardProps {
  signalEnvelope?: LiveDataEnvelope<SignalValue> | null;
}

export const SignalApproachCard: React.FC<SignalApproachCardProps> = ({ signalEnvelope }) => {
  if (!signalEnvelope) return null;

  const sig = signalEnvelope.value;
  const phase = sig.predicted_phase || "GREEN";
  const conf = signalEnvelope.confidence;
  const truthState = signalEnvelope.status;
  const remainingSec = sig.predicted_seconds_remaining || 15;
  const name = sig.intersection_name || "Arlington Signal";

  return (
    <div className="bg-[#090d16]/95 backdrop-blur-xl border border-slate-800 rounded-2xl p-3.5 shadow-2xl max-w-sm w-full text-white ring-1 ring-white/5">
      <div className="flex items-center justify-between mb-2.5">
        <div className="flex items-center gap-1.5 text-xs text-slate-400 font-medium truncate">
          <Radio className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
          <span className="truncate">{name}</span>
        </div>
        <TruthBadge state={truthState} confidence={conf} />
      </div>

      <div className="flex items-center gap-3.5">
        {/* Physical 3-light Traffic Head Graphic (Matte finish) */}
        <div className="w-10 py-2 px-1.5 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col items-center gap-2 shadow-inner">
          {/* RED */}
          <div
            className={clsx(
              "w-6 h-6 rounded-full border transition-all duration-300",
              phase === "RED"
                ? "bg-rose-500 border-rose-300 shadow-[0_0_10px_rgba(244,63,94,0.7)]"
                : "bg-rose-950/30 border-rose-950/40 opacity-20"
            )}
          />
          {/* YELLOW */}
          <div
            className={clsx(
              "w-6 h-6 rounded-full border transition-all duration-300",
              phase === "YELLOW"
                ? "bg-amber-400 border-amber-200 shadow-[0_0_10px_rgba(245,158,11,0.7)]"
                : "bg-amber-950/30 border-amber-950/40 opacity-20"
            )}
          />
          {/* GREEN */}
          <div
            className={clsx(
              "w-6 h-6 rounded-full border transition-all duration-300",
              phase === "GREEN"
                ? "bg-emerald-400 border-emerald-200 shadow-[0_0_10px_rgba(16,185,129,0.7)]"
                : "bg-emerald-950/30 border-emerald-950/40 opacity-20"
            )}
          />
        </div>

        {/* Text Details & Phase Prediction */}
        <div className="flex-1">
          <div className="flex items-baseline gap-2">
            <span
              className={clsx(
                "text-2xl font-black tracking-tight font-mono",
                phase === "GREEN"
                  ? "text-emerald-400"
                  : phase === "YELLOW"
                  ? "text-amber-400"
                  : "text-rose-400"
              )}
            >
              {phase}
            </span>
            <span className="text-sm font-semibold text-slate-300 font-mono">
              ~{remainingSec}s
            </span>
          </div>

          <p className="text-xs text-slate-300 mt-1 leading-snug">
            Signal model predicts transition in ~{remainingSec}s. Cycle length: {sig.cycle_length_sec}s.
          </p>

          <div className="text-[10px] text-slate-500 font-mono mt-1">
            source: {signalEnvelope.source.provider}
          </div>
        </div>
      </div>
    </div>
  );
};
