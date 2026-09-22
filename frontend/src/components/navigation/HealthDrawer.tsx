import React, { useEffect, useState } from "react";
import { useNavigationStore } from "@/store/navigationStore";
import { fetchDataSources, DataSourceInfo } from "@/lib/api";
import { Activity, X, ShieldCheck, AlertCircle, RefreshCw, Server, Zap } from "lucide-react";
import clsx from "clsx";

export const HealthDrawer: React.FC = () => {
  const { isHealthDrawerOpen, setHealthDrawerOpen, sources, setSources } = useNavigationStore();
  const [loading, setLoading] = useState(false);

  const loadSources = async () => {
    setLoading(true);
    try {
      const data = await fetchDataSources();
      setSources(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isHealthDrawerOpen) {
      loadSources();
    }
  }, [isHealthDrawerOpen]);

  if (!isHealthDrawerOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-md z-50 flex items-center justify-center p-4">
      <div className="bg-slate-950 border border-slate-800 rounded-3xl max-w-2xl w-full shadow-2xl flex flex-col overflow-hidden max-h-[85vh]">
        {/* Header */}
        <div className="p-4 px-6 border-b border-slate-800 flex items-center justify-between bg-slate-900/70">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-2xl bg-emerald-950/80 border border-emerald-800/60 flex items-center justify-center text-emerald-400">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-100">Live Data Sources Registry</h3>
              <p className="text-xs text-slate-400">Continuous Ingestion & Circuit Health Audit</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={loadSources}
              className="p-2 rounded-xl text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
              title="Refresh Sources Status"
            >
              <RefreshCw className={clsx("w-4 h-4", loading && "animate-spin")} />
            </button>
            <button
              onClick={() => setHealthDrawerOpen(false)}
              className="p-2 rounded-xl text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Source List */}
        <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-3">
          {sources.map((src) => {
            const isHealthy = src.circuit_state === "CLOSED";
            return (
              <div
                key={src.id}
                className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-slate-100 text-sm">{src.name}</span>
                    <span
                      className={clsx(
                        "text-[10px] font-black uppercase px-2 py-0.5 rounded-full border",
                        isHealthy
                          ? "bg-emerald-950/60 text-emerald-400 border-emerald-800/40"
                          : "bg-rose-950/60 text-rose-400 border-rose-800/40"
                      )}
                    >
                      {src.circuit_state}
                    </span>
                  </div>

                  <p className="text-xs text-slate-400 truncate mt-0.5">{src.provider}</p>
                  <p className="text-[11px] text-slate-500 truncate font-mono mt-1">{src.endpoint}</p>
                </div>

                <div className="flex items-center gap-4 text-right flex-shrink-0">
                  <div>
                    <div className="text-xs font-bold text-emerald-400 font-mono">
                      {src.last_latency_ms !== null && src.last_latency_ms !== undefined
                        ? `${src.last_latency_ms}ms`
                        : "Ready"}
                    </div>
                    <div className="text-[10px] text-slate-500">Latency</div>
                  </div>

                  <div>
                    <div className="text-xs font-bold text-emerald-400">
                      {Math.round(src.reliability_score * 100)}%
                    </div>
                    <div className="text-[10px] text-slate-500">Reliability</div>
                  </div>

                  <div>
                    <div className="text-xs font-semibold text-slate-300">
                      {src.priority}
                    </div>
                    <div className="text-[10px] text-slate-500">Priority</div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Footer */}
        <div className="p-4 px-6 border-t border-slate-800 bg-slate-900/40 flex items-center justify-between text-xs text-slate-400">
          <span>Provenance Invariant: All facts tagged with source, timestamps, and confidence.</span>
          <span className="text-emerald-400 font-semibold">Zero Fake Telemetry</span>
        </div>
      </div>
    </div>
  );
};
