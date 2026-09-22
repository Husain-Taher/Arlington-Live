import React, { useEffect, useState } from "react";
import { useNavigationStore } from "@/store/navigationStore";
import { ManeuverBanner } from "./ManeuverBanner";
import { SignalApproachCard } from "./SignalApproachCard";
import { speechGuidance } from "@/lib/speech";
import { X, Activity, AlertTriangle, RefreshCw } from "lucide-react";
import { evaluateReroute } from "@/lib/api";

export const DriverMode: React.FC = () => {
  const {
    routes,
    setRoutes,
    activeRouteIndex,
    currentStepIndex,
    setCurrentStepIndex,
    stopNavigation,
    speedMph,
    userLocation,
    heading,
    signals,
    soundEnabled,
    setHealthDrawerOpen,
    isOffRoute,
    offRouteMeters,
    setOffRouteStatus,
    destination,
    selectedProfile,
  } = useNavigationStore();

  const routeEnvelope = routes[activeRouteIndex];
  const route = routeEnvelope?.value;
  const step = route?.steps[currentStepIndex] || route?.steps[0];
  const [distanceRemainingFt, setDistanceRemainingFt] = useState<number>(step?.distance_ft || 1000);
  const [recalculating, setRecalculating] = useState(false);

  // Auto-speak instructions when step changes
  useEffect(() => {
    if (step && soundEnabled) {
      speechGuidance.speak(step.instruction);
    }
  }, [step, soundEnabled]);

  // Simulate vehicle progression along the current step
  useEffect(() => {
    if (!step) return;
    setDistanceRemainingFt(step.distance_ft);

    const interval = setInterval(() => {
      setDistanceRemainingFt((prev) => {
        const next = prev - 45;
        if (next <= 50) {
          if (currentStepIndex < (route?.steps.length || 1) - 1) {
            setCurrentStepIndex(currentStepIndex + 1);
          }
          return 50;
        }
        return next;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [step, currentStepIndex, route, setCurrentStepIndex]);

  // Periodic Off-route Evaluation via Backend Map Matching
  useEffect(() => {
    if (!route || !destination || !route.geometry) return;

    const interval = setInterval(async () => {
      try {
        const evalRes = await evaluateReroute(
          userLocation,
          destination,
          route.geometry,
          selectedProfile
        );

        if (evalRes.should_reroute) {
          setOffRouteStatus(true, evalRes.off_route_distance_meters);
          if (evalRes.recalculated_route) {
            setRecalculating(true);
            setTimeout(() => {
              setRoutes([evalRes.recalculated_route!]);
              setOffRouteStatus(false, 0);
              setRecalculating(false);
            }, 1200);
          }
        } else {
          setOffRouteStatus(false, evalRes.off_route_distance_meters);
        }
      } catch (err) {
        // Silently tolerate periodic evaluation hiccups
      }
    }, 8000);

    return () => clearInterval(interval);
  }, [route, destination, userLocation, selectedProfile, setOffRouteStatus, setRoutes]);

  if (!route || !step) return null;

  const arrivalDate = new Date(Date.now() + route.duration_minutes * 60000);
  const etaTimeStr = arrivalDate.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });

  const nearbySignalEnvelope = signals[0] || null;

  return (
    <div className="absolute inset-0 pointer-events-none flex flex-col justify-between p-3 sm:p-5 md:p-6 z-20">
      {/* Top Cockpit: Turn Maneuver + Off-Route Alert */}
      <div className="pointer-events-auto flex flex-col items-center gap-2 max-w-2xl w-full mx-auto">
        {/* Off-Route Alert Banner */}
        {isOffRoute && (
          <div className="w-full bg-amber-950/90 border border-amber-500/60 rounded-2xl px-4 py-2.5 shadow-xl flex items-center justify-between text-amber-200 text-xs backdrop-blur-xl animate-fade-in">
            <div className="flex items-center gap-2 font-semibold">
              <AlertTriangle className="w-4 h-4 text-amber-400 animate-pulse" />
              <span>Off-Route ({Math.round(offRouteMeters)}m from path)</span>
            </div>
            <div className="flex items-center gap-1.5 font-mono text-[11px] text-amber-300">
              <RefreshCw className={recalculating ? "w-3.5 h-3.5 animate-spin" : "w-3.5 h-3.5"} />
              <span>{recalculating ? "Recalculating..." : "Live Reroute Ready"}</span>
            </div>
          </div>
        )}

        <ManeuverBanner step={step} distanceFtRemaining={distanceRemainingFt} />
      </div>

      {/* Center Side: Signal Arrival Advisor */}
      <div className="pointer-events-auto self-start mt-2 max-w-sm">
        <SignalApproachCard signalEnvelope={nearbySignalEnvelope} />
      </div>

      {/* Bottom Cockpit: Automotive HUD Instrument Cluster */}
      <div className="pointer-events-auto bg-[#090d16]/95 backdrop-blur-2xl border border-slate-800 rounded-3xl p-4 sm:p-5 shadow-2xl max-w-2xl w-full mx-auto flex items-center justify-between gap-4 text-white ring-1 ring-white/5">
        {/* Speedometer & Speed Limit Cluster */}
        <div className="flex items-center gap-3 pl-1">
          {/* Speed Limit Sign (Standard US MUTCD Highway style) */}
          <div className="w-11 h-14 bg-white border-2 border-slate-900 rounded-md flex flex-col items-center justify-between py-1 shadow-md">
            <span className="text-[7px] font-black text-slate-900 leading-none tracking-tighter">SPEED</span>
            <span className="text-[7px] font-black text-slate-900 leading-none tracking-tighter">LIMIT</span>
            <span className="text-sm font-black text-slate-950 leading-none font-mono">35</span>
          </div>

          {/* Current Speed */}
          <div className="flex items-baseline gap-1.5">
            <span className="text-4xl sm:text-5xl font-black text-slate-100 tabular-nums font-mono">
              {speedMph}
            </span>
            <div className="text-left">
              <span className="text-[11px] font-black tracking-wider uppercase text-emerald-400 block">
                MPH
              </span>
              <span className="text-[9px] text-slate-500 font-semibold">SPEED</span>
            </div>
          </div>
        </div>

        {/* Trip Stats: Remaining Time & Distance */}
        <div className="flex items-center gap-4 sm:gap-6 border-x border-slate-800/80 px-4 sm:px-6">
          <div className="text-center">
            <div className="text-xl sm:text-2xl font-black text-emerald-400 font-mono">
              {Math.max(1, Math.round(route.duration_minutes))} min
            </div>
            <div className="text-[9px] text-slate-400 font-bold uppercase tracking-wider">
              REMAINING
            </div>
          </div>

          <div className="text-center">
            <div className="text-xl sm:text-2xl font-black text-slate-100 font-mono">
              {route.distance_miles} mi
            </div>
            <div className="text-[9px] text-slate-400 font-bold uppercase tracking-wider">
              DISTANCE
            </div>
          </div>

          <div className="text-center hidden sm:block">
            <div className="text-lg sm:text-xl font-bold text-slate-300 font-mono">
              {etaTimeStr}
            </div>
            <div className="text-[9px] text-slate-400 font-bold uppercase tracking-wider">
              ARRIVE
            </div>
          </div>
        </div>

        {/* Provenance & Exit */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setHealthDrawerOpen(true)}
            className="p-3 rounded-2xl bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 transition-all"
            title="Inspect Data Provenance & Reliability"
          >
            <Activity className="w-4 h-4 text-emerald-400" />
          </button>

          {/* Exit Driver Mode */}
          <button
            onClick={stopNavigation}
            className="py-2.5 px-3.5 sm:px-4 rounded-2xl bg-rose-950/60 hover:bg-rose-900/70 text-rose-300 border border-rose-800/50 transition-all flex items-center gap-1.5 font-bold text-xs"
            title="Exit Driver Mode"
          >
            <X className="w-4 h-4" />
            <span className="hidden sm:inline">END</span>
          </button>
        </div>
      </div>
    </div>
  );
};
