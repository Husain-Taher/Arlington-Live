"use client";

import React from "react";
import dynamic from "next/dynamic";
import { useNavigationStore } from "@/store/navigationStore";
import { SearchBar } from "@/components/navigation/SearchBar";
import { DriverMode } from "@/components/navigation/DriverMode";
import { LayerControl } from "@/components/ui/LayerControl";
import { SignalApproachCard } from "@/components/navigation/SignalApproachCard";
import { RouteAssistant } from "@/components/assistant/RouteAssistant";
import { TruthBadge } from "@/components/ui/TruthBadge";
import { Compass, ShieldCheck, Zap } from "lucide-react";

// Dynamically import MapCanvas to avoid SSR window issues with MapLibre GL
const MapCanvas = dynamic(
  () => import("@/components/map/MapCanvas").then((mod) => mod.MapCanvas),
  { ssr: false }
);

export default function HomePage() {
  const { isNavigating, approachingAdvice } = useNavigationStore();

  return (
    <main className="relative w-screen h-screen overflow-hidden bg-background">
      {/* 3D Map Canvas Engine */}
      <MapCanvas />

      {/* Driver Cockpit Mode or Planning Mode */}
      {isNavigating ? (
        <DriverMode />
      ) : (
        <div className="absolute inset-0 pointer-events-none p-4 md:p-6 flex flex-col justify-between z-10">
          {/* Top Bar: Brand, Truth State Legend & Search */}
          <div className="flex flex-col gap-4 pointer-events-auto max-w-2xl">
            {/* Top Brand Header */}
            <div className="bg-slate-950/90 backdrop-blur-2xl border border-slate-800 rounded-3xl p-3 px-5 shadow-2xl flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-2xl bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center text-slate-950 font-black shadow-lg shadow-cyan-500/30">
                  <Compass className="w-5 h-5 stroke-[2.5]" />
                </div>
                <div>
                  <h1 className="text-base font-black tracking-tight text-white flex items-center gap-2">
                    ARLINGTON LIVE
                    <span className="text-[10px] uppercase font-extrabold bg-cyan-950 text-cyan-400 border border-cyan-800/60 px-2 py-0.5 rounded-md">
                      Digital Twin
                    </span>
                  </h1>
                  <p className="text-[11px] text-slate-400 font-medium">
                    Arlington Open GIS &bull; Signal Intelligence &bull; Verified NLP
                  </p>
                </div>
              </div>

              {/* Truth State Chips */}
              <div className="hidden sm:flex items-center gap-1.5">
                <TruthBadge state="LIVE" showPercent={false} />
                <TruthBadge state="PREDICTED" showPercent={false} />
              </div>
            </div>

            {/* Natural Search Bar & Route Utility Options */}
            <SearchBar />
          </div>

          {/* Bottom Controls & Approaching Signal Card */}
          <div className="flex items-end justify-between pointer-events-auto">
            <div className="max-w-xs w-full">
              {approachingAdvice && (
                <SignalApproachCard advice={approachingAdvice} />
              )}
            </div>

            <div className="mb-2">
              <LayerControl />
            </div>
          </div>
        </div>
      )}

      {/* AI Copilot Dialog */}
      <RouteAssistant />
    </main>
  );
}
