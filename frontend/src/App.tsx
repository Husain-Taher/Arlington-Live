import React from "react";
import { useNavigationStore } from "@/store/navigationStore";
import { MapCanvas } from "@/components/map/MapCanvas";
import { SearchBar } from "@/components/navigation/SearchBar";
import { DriverMode } from "@/components/navigation/DriverMode";
import { LayerControl } from "@/components/ui/LayerControl";
import { SignalApproachCard } from "@/components/navigation/SignalApproachCard";
import { RouteAssistant } from "@/components/assistant/RouteAssistant";
import { HealthDrawer } from "@/components/navigation/HealthDrawer";
import { LandmarkCard } from "@/components/navigation/LandmarkCard";
import { TruthBadge } from "@/components/ui/TruthBadge";
import { Compass, Activity } from "lucide-react";

export default function App() {
  const { isNavigating, routes, signals, buildings, setHealthDrawerOpen, setSelectedBuilding, startNavigation, setMapLayout } = useNavigationStore();

  React.useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const layoutParam = params.get("layout");
    const viewParam = params.get("view");

    if (layoutParam && ["satellite", "scenic", "obsidian", "daylight"].includes(layoutParam)) {
      setMapLayout(layoutParam as any);
    }

    if (viewParam === "health") {
      setHealthDrawerOpen(true);
    }
    if (viewParam === "nav" && routes.length > 0) {
      startNavigation();
    }
    if (viewParam === "landmark" && buildings.length > 0) {
      setSelectedBuilding(buildings[0]);
    }
  }, [routes, buildings, setMapLayout, setHealthDrawerOpen, startNavigation, setSelectedBuilding]);

  const currentSignalEnvelope = signals[0] || null;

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
            <div className="bg-[#090d16]/95 backdrop-blur-2xl border border-slate-800 rounded-3xl p-3 px-5 shadow-2xl flex items-center justify-between ring-1 ring-white/5">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-2xl bg-emerald-600 border border-emerald-400/40 flex items-center justify-center text-slate-950 font-black shadow-lg shadow-emerald-950">
                  <Compass className="w-5 h-5 stroke-[2.5]" />
                </div>
                <div>
                  <h1 className="text-base font-black tracking-tight text-white flex items-center gap-2">
                    ARLINGTON LIVE
                    <span className="text-[10px] uppercase font-extrabold bg-slate-900 text-emerald-300 border border-slate-700 px-2 py-0.5 rounded-full">
                      Digital Twin
                    </span>
                  </h1>
                  <p className="text-[11px] text-slate-400 font-medium">
                    City GIS • OSM Nominatim • Dynamic OSRM • STAC Imagery
                  </p>
                </div>
              </div>

              {/* Data Sources Audit Button & State Chips */}
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setHealthDrawerOpen(true)}
                  className="px-2.5 py-1.5 rounded-xl bg-slate-900/90 hover:bg-slate-800 border border-slate-700 text-[11px] font-bold text-slate-300 flex items-center gap-1.5 transition-colors"
                  title="Audit Live Sources & Circuit Breakers"
                >
                  <Activity className="w-3.5 h-3.5 text-emerald-400" />
                  <span className="hidden sm:inline">Data Health</span>
                </button>

                <div className="hidden md:flex items-center gap-1.5">
                  <TruthBadge state="LIVE" showPercent={false} />
                  <TruthBadge state="SYNCHRONIZED" showPercent={false} />
                  <TruthBadge state="PREDICTED" showPercent={false} />
                </div>
              </div>
            </div>

            {/* Natural Search Bar & Route Utility Options */}
            <SearchBar />
          </div>

          {/* Bottom Controls & Approaching Signal Card */}
          <div className="flex items-end justify-between pointer-events-auto">
            <div className="max-w-xs w-full">
              {currentSignalEnvelope && (
                <SignalApproachCard signalEnvelope={currentSignalEnvelope} />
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

      {/* 3D Landmark Interactive Inspection Card */}
      <LandmarkCard />

      {/* Live Data Sources Audit Drawer */}
      <HealthDrawer />
    </main>
  );
}
