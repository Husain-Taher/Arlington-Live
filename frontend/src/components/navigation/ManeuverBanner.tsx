import React from "react";
import { RouteStep } from "@/lib/api";
import { 
  ArrowUp, 
  ArrowRight, 
  ArrowLeft, 
  CornerUpRight, 
  CornerUpLeft, 
  MapPin,
  Split
} from "lucide-react";

interface ManeuverBannerProps {
  step: RouteStep;
  distanceFtRemaining: number;
}

export const ManeuverBanner: React.FC<ManeuverBannerProps> = ({ step, distanceFtRemaining }) => {
  const getManeuverIcon = () => {
    const man = step.maneuver.toLowerCase();
    if (man.includes("left")) {
      return <CornerUpLeft className="w-9 h-9 text-white stroke-[2.75]" />;
    }
    if (man.includes("right")) {
      return <CornerUpRight className="w-9 h-9 text-white stroke-[2.75]" />;
    }
    if (man.includes("fork") || man.includes("merge")) {
      return <Split className="w-9 h-9 text-white stroke-[2.75]" />;
    }
    if (man === "arrive") {
      return <MapPin className="w-9 h-9 text-emerald-300 stroke-[2.75]" />;
    }
    return <ArrowUp className="w-9 h-9 text-white stroke-[2.75]" />;
  };

  const formatDistance = (ft: number) => {
    if (ft >= 5280) {
      return `${(ft / 5280).toFixed(1)} mi`;
    }
    if (ft >= 1000) {
      return `${Math.round(ft / 100) * 100} ft`;
    }
    return `${Math.round(ft / 50) * 50} ft`;
  };

  return (
    <div className="bg-gradient-to-b from-[#064e3b]/95 to-[#03281e]/98 backdrop-blur-2xl border-2 border-emerald-600/60 rounded-3xl p-4 sm:p-5 shadow-2xl flex items-center gap-4 sm:gap-5 text-white max-w-2xl w-full mx-auto ring-1 ring-white/10">
      {/* High-contrast directional signbox */}
      <div className="flex-shrink-0 w-16 h-16 rounded-2xl bg-[#022018] border border-emerald-500/40 flex items-center justify-center shadow-inner">
        {getManeuverIcon()}
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-baseline gap-2.5">
          <span className="text-3xl sm:text-4xl font-black tracking-tight text-white font-mono">
            {formatDistance(distanceFtRemaining)}
          </span>
          <span className="text-[11px] uppercase font-bold tracking-widest text-emerald-300 bg-emerald-950/80 px-2 py-0.5 rounded-full border border-emerald-700/50">
            {step.maneuver.replace("_", " ")}
          </span>
        </div>

        <h2 className="text-lg sm:text-xl font-extrabold truncate text-white mt-1 tracking-tight">
          {step.road_name}
        </h2>

        {step.lane_guidance && (
          <div className="mt-1.5 flex items-center gap-2 text-xs text-emerald-200/90 font-medium">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            <span className="tracking-wide">{step.lane_guidance}</span>
          </div>
        )}
      </div>
    </div>
  );
};
