import React, { useState } from "react";
import { useNavigationStore } from "@/store/navigationStore";
import { queryAssistant } from "@/lib/api";
import { Sparkles, X, Send, Bot, User, ArrowRight } from "lucide-react";
import clsx from "clsx";

export const RouteAssistant: React.FC = () => {
  const { isAssistantOpen, setAssistantOpen, routes, activeRouteIndex, setSelectedProfile } = useNavigationStore();
  const [messages, setMessages] = useState<Array<{ sender: "user" | "assistant"; text: string; action?: string }>>([
    {
      sender: "assistant",
      text: "Hello! I am your Arlington Live navigation copilot. You can ask me about route choices, upcoming intersections, signal cycles, or detours."
    }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  if (!isAssistantOpen) return null;

  const currentRoute = routes[activeRouteIndex];

  const handleSend = async (queryText?: string) => {
    const textToSend = queryText || input;
    if (!textToSend.trim()) return;

    setMessages((prev) => [...prev, { sender: "user", text: textToSend }]);
    if (!queryText) setInput("");
    setLoading(true);

    try {
      const res = await queryAssistant(textToSend, currentRoute?.id);
      
      // Auto-trigger action if applicable
      if (res.suggested_action === "SET_PROFILE_EASIEST") {
        setSelectedProfile("easiest");
      }

      setMessages((prev) => [
        ...prev,
        {
          sender: "assistant",
          text: res.response_text,
          action: res.suggested_action
        }
      ]);
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "assistant",
          text: "I am having trouble connecting to the intelligence layer. Please try again."
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const samplePrompts = [
    "Why did you choose this route?",
    "Show me the easiest route",
    "How are the traffic lights ahead?",
  ];

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-md z-50 flex items-center justify-center p-4">
      <div className="bg-slate-950 border border-slate-800 rounded-3xl max-w-lg w-full shadow-2xl flex flex-col overflow-hidden max-h-[85vh]">
        {/* Header */}
        <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/60">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-slate-900 border border-slate-700 flex items-center justify-center text-emerald-400">
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-100">Arlington Route Copilot</h3>
              <p className="text-[11px] text-slate-400">Natural Navigation Intelligence</p>
            </div>
          </div>

          <button
            onClick={() => setAssistantOpen(false)}
            className="p-2 rounded-xl text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Message Thread */}
        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3 min-h-[260px]">
          {messages.map((m, idx) => (
            <div
              key={idx}
              className={clsx(
                "flex items-start gap-3 max-w-[85%]",
                m.sender === "user" ? "self-end flex-row-reverse" : "self-start"
              )}
            >
              <div
                className={clsx(
                  "w-7 h-7 rounded-xl flex items-center justify-center flex-shrink-0 text-xs",
                  m.sender === "user"
                    ? "bg-emerald-950 border border-emerald-800 text-emerald-300"
                    : "bg-slate-900 border border-slate-700 text-slate-300"
                )}
              >
                {m.sender === "user" ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
              </div>

              <div
                className={clsx(
                  "p-3 rounded-2xl text-xs leading-relaxed",
                  m.sender === "user"
                    ? "bg-emerald-700 text-white rounded-tr-none shadow-md shadow-emerald-950/50"
                    : "bg-slate-900 border border-slate-800 text-slate-200 rounded-tl-none"
                )}
              >
                {m.text}
              </div>
            </div>
          ))}
          {loading && (
            <div className="self-start flex items-center gap-2 text-xs text-emerald-400 animate-pulse pl-10">
              <span>Synthesizing route reasoning...</span>
            </div>
          )}
        </div>

        {/* Quick prompt chips */}
        <div className="p-3 border-t border-slate-900 bg-slate-900/30 flex flex-wrap gap-1.5">
          {samplePrompts.map((p, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(p)}
              className="text-[11px] font-medium py-1 px-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 transition-colors"
            >
              {p}
            </button>
          ))}
        </div>

        {/* Input bar */}
        <div className="p-3 border-t border-slate-800 bg-slate-900/50 flex items-center gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="Ask anything about your route..."
            className="flex-1 bg-slate-950 border border-slate-800 rounded-2xl px-3.5 py-2.5 text-xs text-slate-100 placeholder-slate-500 outline-none focus:border-emerald-500 transition-colors"
          />
          <button
            onClick={() => handleSend()}
            disabled={!input.trim()}
            className="p-2.5 rounded-2xl bg-emerald-500 hover:bg-emerald-400 disabled:opacity-40 text-slate-950 font-bold transition-all"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
