import React from "react";
import { useNavigationStore } from "@/store/navigationStore";
import { MapLayoutMode } from "@/lib/constants";
import { Volume2, VolumeX, TrafficCone, Building2, Radio } from "lucide-react";
import clsx from "clsx";

export const LayerControl: React.FC = () => {
  const {
    layers,
    toggleLayer,
    soundEnabled,
    toggleSound,
    mapLayout,
    setMapLayout
  } = useNavigationStore();

  const layoutOptions: { id: MapLayoutMode; label: string; icon: string }[] = [
    { id: "satellite", label: "Sat", icon: "🛰️" },
    { id: "scenic", label: "Scenic", icon: "🌲" },
    { id: "obsidian", label: "Night", icon: "🌃" },
    { id: "daylight", label: "Day", icon: "🗺️" },
  ];

  return (
    <div className="bg-[#090d16]/95 backdrop-blur-2xl border border-slate-800 rounded-2xl p-2 shadow-2xl flex flex-col gap-1.5 text-slate-300 ring-1 ring-white/5 w-44">
      {/* Map Layout Modes */}
      <div className="text-[9px] font-black uppercase tracking-wider text-slate-400 px-1 pt-0.5">
        Map Basemap
      </div>
      <div className="grid grid-cols-2 gap-1">
        {layoutOptions.map((opt) => (
          <button
            key={opt.id}
            onClick={() => setMapLayout(opt.id)}
            className={clsx(
              "flex items-center justify-center gap-1.5 px-2 py-1.5 rounded-xl text-[11px] font-bold transition-all",
              mapLayout === opt.id
                ? "bg-emerald-500 text-slate-950 shadow-md font-extrabold"
                : "bg-slate-900/90 text-slate-400 hover:text-slate-200 hover:bg-slate-800 border border-slate-800/80"
            )}
            title={`Switch to ${opt.label} Basemap`}
          >
            <span>{opt.icon}</span>
            <span>{opt.label}</span>
          </button>
        ))}
      </div>

      <div className="h-px bg-slate-800/80 my-0.5" />

      {/* Layer Toggles */}
      <div className="text-[9px] font-black uppercase tracking-wider text-slate-400 px-1">
        Live Overlays
      </div>

      <button
        onClick={() => toggleLayer("signals")}
        className={clsx(
          "flex items-center gap-2 px-2.5 py-1.5 rounded-xl text-xs font-semibold transition-all",
          layers.signals ? "bg-slate-800/90 text-emerald-300 border border-slate-700" : "hover:bg-slate-900/80 text-slate-400"
        )}
        title="Toggle Arlington Traffic Signals"
      >
        <Radio className="w-3.5 h-3.5 text-emerald-400" />
        <span>Signals</span>
      </button>

      <button
        onClick={() => toggleLayer("traffic")}
        className={clsx(
          "flex items-center gap-2 px-2.5 py-1.5 rounded-xl text-xs font-semibold transition-all",
          layers.traffic ? "bg-slate-800/90 text-amber-300 border border-slate-700" : "hover:bg-slate-900/80 text-slate-400"
        )}
        title="Toggle Live Traffic Flow"
      >
        <TrafficCone className="w-3.5 h-3.5 text-amber-400" />
        <span>Traffic</span>
      </button>

      <button
        onClick={() => toggleLayer("buildings3d")}
        className={clsx(
          "flex items-center gap-2 px-2.5 py-1.5 rounded-xl text-xs font-semibold transition-all",
          layers.buildings3d ? "bg-slate-800/90 text-teal-300 border border-slate-700" : "hover:bg-slate-900/80 text-slate-400"
        )}
        title="Toggle 3D Digital Twin"
      >
        <Building2 className="w-3.5 h-3.5 text-teal-400" />
        <span>3D Twin</span>
      </button>

      <div className="h-px bg-slate-800/80 my-0.5" />

      <button
        onClick={toggleSound}
        className={clsx(
          "flex items-center gap-2 px-2.5 py-1.5 rounded-xl text-xs font-semibold transition-all",
          soundEnabled ? "bg-slate-800/90 text-slate-200 border border-slate-700" : "hover:bg-slate-900/80 text-slate-500"
        )}
        title="Toggle Voice Guidance"
      >
        {soundEnabled ? <Volume2 className="w-3.5 h-3.5 text-emerald-400" /> : <VolumeX className="w-3.5 h-3.5 text-slate-500" />}
        <span>Voice</span>
      </button>
    </div>
  );
};
