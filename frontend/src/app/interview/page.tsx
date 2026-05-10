"use client";
import React, { useState, useEffect } from "react";
import Header from "@/components/Header";
import {
  BrainCircuit,
  Zap,
  ChevronRight,
  Database,
  Code,
  Lock,
  ShieldCheck,
  Search,
  Filter,
  ArrowUpRight,
  Network,
  Target,
  TrendingUp,
  RefreshCcw
} from "lucide-react";
import { useRouter } from "next/navigation";

interface InterviewQuestion {
  id: string;
  topic: string;
  difficulty: string;
  question_text: string;
  dataset_script?: string;
}

export default function MasterHubPage() {
  const [questions, setQuestions] = useState<InterviewQuestion[]>([]);
  const [graph, setGraph] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedDifficulty, setSelectedDifficulty] = useState<string>("all");
  const [activeTab, setActiveTab] = useState<"library" | "graph">("library");
  const [debugMode, setDebugMode] = useState(false);
  const router = useRouter();

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

  const fetchData = async () => {
    try {
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/login");
        return;
      }

      const [libRes, graphRes] = await Promise.all([
        fetch(`${API_URL}/interview/library`, {
          headers: { "Authorization": `Bearer ${token}` }
        }),
        fetch(`${API_URL}/skill-graph/graph`, {
          headers: { "Authorization": `Bearer ${token}` }
        })
      ]);

      if (libRes.status === 403 || graphRes.status === 403) {
        // Track intent to upgrade
        fetch(`${API_URL}/tutor/track-intent`, { 
          method: "POST", 
          headers: { "Authorization": `Bearer ${token}` } 
        }).catch(e => console.error("Track intent failed", e));
        
        router.push("/market");
        return;
      }

      if (libRes.ok && graphRes.ok) {
        const libData = await libRes.json();
        const graphData = await graphRes.json();
        setQuestions(libData);
        setGraph(graphData);
      }
    } catch (err) {
      console.error("Failed to fetch hub data:", err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [router]);

  const handleRecalculate = () => {
    setRefreshing(true);
    fetchData();
  };

  const filteredQuestions = questions.filter(q => {
    const matchesSearch = q.topic.toLowerCase().includes(searchTerm.toLowerCase()) ||
      q.question_text.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesDifficulty = selectedDifficulty === "all" || q.difficulty === selectedDifficulty;
    return matchesSearch && matchesDifficulty;
  });

  const handleStart = (id: string) => {
    router.push(`/interview/room?id=${id}`);
  };

  // Mastery Stats
  const nodes = graph?.nodes || [];
  const completedNodes = nodes.filter((n: any) => n.mastery > 0.8).length;
  const masteryPercentage = nodes.length > 0 ? Math.round((completedNodes / nodes.length) * 100) : 0;

  return (
    <div className="min-h-screen bg-[#0a0a0c] text-zinc-300 font-sans pb-20 selection:bg-indigo-500/30">
      <Header />

      {/* Hero Section */}
      <section className="relative pt-20 pb-16 px-6 overflow-hidden">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[500px] bg-indigo-600/10 blur-[120px] rounded-full pointer-events-none" />
        <div className="max-w-6xl mx-auto relative">
          <div className="flex flex-col items-center text-center mb-12">
            <div className="flex items-center gap-4 mb-6">
              <div className="inline-flex items-center gap-2 px-3 py-1 bg-indigo-500/10 border border-indigo-500/20 rounded-full">
                <ShieldCheck size={14} className="text-indigo-500 fill-indigo-500/20" />
                <span className="text-[10px] font-black uppercase tracking-[0.2em] text-indigo-400">Master Tier Dashboard</span>
              </div>
              <button
                onClick={() => setDebugMode(!debugMode)}
                className={`px-3 py-1 rounded-full border text-[9px] font-black uppercase tracking-widest transition-all ${debugMode ? "bg-red-500/10 border-red-500/50 text-red-500" : "bg-zinc-900 border-zinc-800 text-zinc-600"
                  }`}
              >
                Debug {debugMode ? "ON" : "OFF"}
              </button>
            </div>
            <h1 className="text-5xl md:text-6xl font-black text-white mb-6 tracking-tight leading-tight">
              The <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-blue-500">Master Hub</span>
            </h1>

            {/* Quick Stats */}
            <div className="flex gap-6 mt-4">
              <div className="flex flex-col items-center">
                <span className="text-[10px] font-black text-zinc-500 uppercase tracking-widest mb-1">Global Mastery</span>
                <div className="text-2xl font-black text-white">%{masteryPercentage}</div>
              </div>
              <div className="w-px h-10 bg-zinc-800" />
              <div className="flex flex-col items-center">
                <span className="text-[10px] font-black text-zinc-500 uppercase tracking-widest mb-1">Skills Map</span>
                <div className="text-2xl font-black text-white">{nodes.length} Nodes</div>
              </div>
              <div className="w-px h-10 bg-zinc-800" />
              <div className="flex flex-col items-center">
                <span className="text-[10px] font-black text-zinc-500 uppercase tracking-widest mb-1">Questions</span>
                <div className="text-2xl font-black text-white">{questions.length} Active</div>
              </div>
            </div>
          </div>

          {/* Unified Navigation Tabs */}
          <div className="flex items-center justify-center gap-4 mb-12">
            <button
              onClick={() => setActiveTab("library")}
              className={`flex items-center gap-2 px-8 py-4 rounded-2xl text-[10px] font-black uppercase tracking-[0.2em] transition-all ${activeTab === "library" ? "bg-indigo-600 text-white shadow-xl shadow-indigo-600/30" : "bg-zinc-900/50 text-zinc-500 border border-zinc-800 hover:border-zinc-700"
                }`}
            >
              <Code size={16} />
              Interview Library
            </button>
            <button
              onClick={() => setActiveTab("graph")}
              className={`flex items-center gap-2 px-8 py-4 rounded-2xl text-[10px] font-black uppercase tracking-[0.2em] transition-all ${activeTab === "graph" ? "bg-blue-600 text-white shadow-xl shadow-blue-600/30" : "bg-zinc-900/50 text-zinc-500 border border-zinc-800 hover:border-zinc-700"
                }`}
            >
              <Network size={16} />
              Skill Graph
            </button>
            <button
              onClick={handleRecalculate}
              disabled={refreshing}
              className="p-4 bg-zinc-900 border border-zinc-800 rounded-2xl text-zinc-500 hover:text-white hover:border-zinc-700 transition-all disabled:opacity-50"
              title="Recalculate Progress"
            >
              <RefreshCcw size={16} className={refreshing ? "animate-spin" : ""} />
            </button>
          </div>

          {activeTab === "library" ? (
            <>
              {/* Search & Filter Bar */}
              <div className="flex flex-col md:flex-row gap-4 mb-12">
                <div className="flex-1 relative group">
                  <div className="absolute inset-0 bg-gradient-to-r from-indigo-600/20 to-blue-600/20 rounded-2xl blur opacity-0 group-focus-within:opacity-100 transition-opacity" />
                  <div className="relative bg-zinc-900/50 border border-zinc-800 rounded-2xl flex items-center px-4 focus-within:border-indigo-500/50 transition-all">
                    <Search size={20} className="text-zinc-500" />
                    <input
                      type="text"
                      placeholder="Soru veya konu ara..."
                      className="w-full bg-transparent border-none focus:ring-0 px-4 py-4 text-white text-sm"
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                    />
                  </div>
                </div>
                <div className="flex gap-2">
                  {["all", "beginner", "intermediate", "advanced"].map((diff) => (
                    <button
                      key={diff}
                      onClick={() => setSelectedDifficulty(diff)}
                      className={`px-6 rounded-2xl border text-[10px] font-black uppercase tracking-widest transition-all ${selectedDifficulty === diff
                          ? "bg-white text-black border-white"
                          : "bg-zinc-900/50 border-zinc-800 text-zinc-500 hover:border-zinc-700"
                        }`}
                    >
                      {diff === "all" ? "Hepsi" : diff}
                    </button>
                  ))}
                </div>
              </div>

              {/* Grid */}
              {loading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {[1, 2, 3, 4, 5, 6].map(i => (
                    <div key={i} className="h-[280px] bg-zinc-900/50 border border-zinc-800 rounded-3xl animate-pulse" />
                  ))}
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {filteredQuestions.map((q) => (
                    <div
                      key={q.id}
                      className="group relative bg-zinc-900/30 border border-zinc-800/50 rounded-3xl p-6 hover:border-indigo-500/30 hover:bg-zinc-900/50 transition-all duration-500 flex flex-col h-full"
                    >
                      <div className="flex items-center justify-between mb-4">
                        <div className={`px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest ${q.difficulty === 'beginner' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
                            q.difficulty === 'intermediate' ? 'bg-indigo-500/10 text-indigo-400 border border-indigo-500/20' :
                              'bg-red-500/10 text-red-400 border border-red-500/20'
                          }`}>
                          {q.difficulty}
                        </div>
                        {q.dataset_script && (
                          <div className="flex items-center gap-1.5 text-zinc-500" title="Dataset Included">
                            <Database size={14} />
                            <span className="text-[9px] font-bold uppercase tracking-tighter">SKLEARN</span>
                          </div>
                        )}
                      </div>

                      <h3 className="text-xl font-bold text-white mb-3 group-hover:text-indigo-400 transition-colors">
                        {q.topic}
                      </h3>

                      <p className="text-zinc-500 text-xs leading-relaxed mb-6 flex-1 line-clamp-3">
                        {q.question_text}
                      </p>

                      <div className="pt-4 border-t border-zinc-800/50 flex items-center justify-between">
                        <div className="flex items-center gap-2 text-zinc-600">
                          <Code size={14} />
                          <span className="text-[9px] font-black uppercase tracking-widest">Coding Task</span>
                        </div>
                        <button
                          onClick={() => handleStart(q.id)}
                          className="flex items-center gap-2 px-4 py-2 bg-zinc-800 hover:bg-white hover:text-black rounded-xl text-[10px] font-black uppercase tracking-widest transition-all group/btn"
                        >
                          Başlat
                          <ArrowUpRight size={14} className="group-hover/btn:translate-x-0.5 group-hover/btn:-translate-y-0.5 transition-transform" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </>
          ) : (
            /* Skill Graph Section */
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {nodes.map((node: any) => {
                const userMastery = graph?.user_state?.mastery_states?.[node.skill_id];
                const masteryValue = userMastery?.p_mastery || 0;
                const isMastered = userMastery?.mastery_status === "mastered" || masteryValue > 0.8;

                return (
                  <div
                    key={node.skill_id}
                    className={`p-8 rounded-[2.5rem] border transition-all duration-500 group relative overflow-hidden ${isMastered
                        ? 'bg-emerald-500/5 border-emerald-500/20'
                        : masteryValue > 0
                          ? 'bg-indigo-500/5 border-indigo-500/20'
                          : 'bg-zinc-900/30 border-zinc-800 hover:border-zinc-700'
                      }`}
                  >
                    <div className="relative z-10">
                      <div className="flex justify-between items-start mb-6">
                        <div className={`p-3 rounded-2xl border ${isMastered
                            ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-500'
                            : masteryValue > 0
                              ? 'bg-indigo-500/10 border-indigo-500/20 text-indigo-400'
                              : 'bg-zinc-800 border-zinc-700 text-zinc-500'
                          }`}>
                          <Target size={24} />
                        </div>
                        <div className="flex flex-col items-end">
                          <span className="text-[10px] font-black uppercase tracking-widest text-zinc-500 mb-1">Mastery</span>
                          <span className={`text-lg font-black ${isMastered ? 'text-emerald-500' : masteryValue > 0 ? 'text-indigo-400' : 'text-zinc-600'}`}>
                            %{Math.round(masteryValue * 100)}
                          </span>
                        </div>
                      </div>

                      <h3 className="text-xl font-bold text-white mb-2 group-hover:text-indigo-400 transition-colors">{node.name}</h3>
                      <p className="text-zinc-500 text-xs mb-6 leading-relaxed line-clamp-2">{node.description}</p>

                      <div className="space-y-4">
                        <div className="w-full h-1 bg-zinc-800 rounded-full overflow-hidden">
                          <div
                            className={`h-full transition-all duration-1000 ${isMastered ? 'bg-emerald-500 shadow-[0_0_10px_rgba(16,185,129,0.5)]' : 'bg-indigo-500 shadow-[0_0_10px_rgba(99,102,241,0.5)]'}`}
                            style={{ width: `${masteryValue * 100}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* Debug Mode Data */}
          {debugMode && (
            <div className="mt-12 p-6 bg-zinc-950 border border-red-500/20 rounded-2xl font-mono text-[10px]">
              <h4 className="text-red-500 mb-2 font-black uppercase tracking-widest">Debug Info</h4>
              <pre className="text-zinc-500">{JSON.stringify({ questions, graph }, null, 2)}</pre>
            </div>
          )}

          {!loading && filteredQuestions.length === 0 && activeTab === "library" && (
            <div className="flex flex-col items-center justify-center py-20 text-zinc-600 gap-4">
              <Search size={48} strokeWidth={1} />
              <span className="text-sm font-medium">Aradığınız kriterlere uygun soru bulunamadı.</span>
            </div>
          )}
        </div>
      </section>

      {/* Feature Highlight */}
      <section className="max-w-6xl mx-auto px-6 grid grid-cols-1 md:grid-cols-3 gap-8 py-12">
        <div className="p-8 rounded-3xl bg-gradient-to-br from-zinc-900 to-zinc-950 border border-zinc-800 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <BrainCircuit size={80} />
          </div>
          <h4 className="text-lg font-bold text-white mb-3 flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-blue-500/10 flex items-center justify-center text-blue-500">
              <BrainCircuit size={18} />
            </div>
            Smart Mastery
          </h4>
          <p className="text-zinc-500 text-sm leading-relaxed">
            Skill Graph ve Interview verileri birleşerek size en doğru öğrenme yolunu çizer.
          </p>
        </div>

        <div className="p-8 rounded-3xl bg-gradient-to-br from-zinc-900 to-zinc-950 border border-zinc-800 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <TrendingUp size={80} />
          </div>
          <h4 className="text-lg font-bold text-white mb-3 flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-purple-500/10 flex items-center justify-center text-purple-500">
              <TrendingUp size={18} />
            </div>
            Unified Progress
          </h4>
          <p className="text-zinc-500 text-sm leading-relaxed">
            Mülakat başarılarınız doğrudan beceri ağacınıza yansır ve yeni seviyelerin kilidini açar.
          </p>
        </div>

        <div className="p-8 rounded-3xl bg-gradient-to-br from-zinc-900 to-zinc-950 border border-zinc-800 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <ChevronRight size={80} />
          </div>
          <h4 className="text-lg font-bold text-white mb-3 flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-green-500/10 flex items-center justify-center text-green-500">
              <ChevronRight size={18} />
            </div>
            Recalculation
          </h4>
          <p className="text-zinc-500 text-sm leading-relaxed">
            Sistem her adımda ilerlemenizi yeniden hesaplayarak güncel kalmanızı sağlar.
          </p>
        </div>
      </section>
    </div>
  );
}
