"use client";
import React, { useState, useEffect } from "react";
import Header from "@/components/Header";
import { 
  Network, 
  Lock, 
  CheckCircle2, 
  Circle, 
  TrendingUp, 
  Zap,
  ArrowRight,
  BrainCircuit,
  Target
} from "lucide-react";
import { useRouter } from "next/navigation";

export default function SkillGraphPage() {
  const [graph, setGraph] = useState<any>(null);
  const [session, setSession] = useState<any>(null);
  const [recommendation, setRecommendation] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [debugMode, setDebugMode] = useState(false);
  const router = useRouter();

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/login");
        return;
      }

      try {
        const [statusRes, graphRes, recommendRes] = await Promise.all([
          fetch(`${API_URL}/tutor/status`, { headers: { "Authorization": `Bearer ${token}` } }),
          fetch(`${API_URL}/skill-graph/graph`, { headers: { "Authorization": `Bearer ${token}` } }),
          fetch(`${API_URL}/skill-graph/recommend`, { headers: { "Authorization": `Bearer ${token}` } })
        ]);

        if (graphRes.status === 403) {
          setError("PREMIUM_REQUIRED");
          // Track intent to upgrade
          fetch(`${API_URL}/tutor/track-intent`, { 
            method: "POST", 
            headers: { "Authorization": `Bearer ${token}` } 
          }).catch(e => console.error("Track intent failed", e));
          
          const statusData = await statusRes.json();
          setSession(statusData.session);
          setLoading(false);
          return;
        }

        const statusData = await statusRes.json();
        const graphData = await graphRes.json();
        const recommendData = await recommendRes.json();

        setSession(statusData.session);
        setGraph(graphData);
        setRecommendation(recommendData);
      } catch (err) {
        console.error("Fetch error:", err);
        setError("Bağlantı hatası oluştu.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [API_URL, router]);

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0a0a0c] text-white flex flex-col items-center justify-center">
        <Zap className="animate-pulse text-indigo-500 mb-4" size={48} />
        <div className="text-[10px] font-black uppercase tracking-[0.3em] text-indigo-500/50">Yükleniyor...</div>
      </div>
    );
  }

  if (error === "PREMIUM_REQUIRED") {
    return (
      <div className="min-h-screen bg-[#0a0a0c] text-white">
        <Header />
        <main className="max-w-4xl mx-auto px-6 py-20 text-center">
          <div className="inline-flex p-6 bg-indigo-500/10 rounded-full border border-indigo-500/20 mb-8">
            <Lock size={48} className="text-indigo-500" />
          </div>
          <h1 className="text-5xl font-black mb-6 tracking-tight">
            Skill Graph <span className="text-indigo-500">Pro Özelliktir</span>
          </h1>
          <p className="text-zinc-500 text-xl mb-12 max-w-2xl mx-auto leading-relaxed">
            Kişiselleştirilmiş öğrenme yol haritası, adaptive zorluk seviyeleri ve detaylı beceri analizi için Pro pakete geçiş yapın.
          </p>
          <button 
            onClick={() => router.push("/market")}
            className="px-12 py-6 bg-indigo-600 hover:bg-indigo-500 text-white rounded-2xl font-black uppercase tracking-[0.2em] text-xs transition-all shadow-xl shadow-indigo-600/30 active:scale-95"
          >
            Paketleri İncele
          </button>
        </main>
      </div>
    );
  }

  const nodes = graph?.nodes || [];
  const completedNodes = nodes.filter((n: any) => n.mastery > 0.8).length;
  const masteryPercentage = nodes.length > 0 ? Math.round((completedNodes / nodes.length) * 100) : 0;

  return (
    <div className="min-h-screen bg-[#0a0a0c] text-zinc-300 font-sans selection:bg-indigo-500/30">
      <Header />
      
      <main className="max-w-7xl mx-auto px-6 py-12">
        <div className="flex flex-col md:flex-row items-end justify-between gap-6 mb-12">
          <div>
            <div className="flex items-center gap-2 text-indigo-500 mb-2">
              <Network size={20} />
              <span className="text-[10px] font-black uppercase tracking-widest">Kişisel Gelişim Haritası</span>
            </div>
            <h1 className="text-5xl font-black text-white tracking-tighter">Skill <span className="bg-gradient-to-r from-indigo-400 to-blue-500 bg-clip-text text-transparent">Graph</span></h1>
          </div>
          
          <div className="flex gap-4">
            <button 
              onClick={() => setDebugMode(!debugMode)}
              className={`px-4 py-2 rounded-xl border text-[9px] font-black uppercase tracking-widest transition-all ${
                debugMode ? "bg-red-500/10 border-red-500/50 text-red-500" : "bg-zinc-900 border-zinc-800 text-zinc-600 hover:text-zinc-400"
              }`}
            >
              Debug {debugMode ? "ON" : "OFF"}
            </button>
            <div className="px-6 py-3 bg-zinc-900/50 rounded-2xl border border-zinc-800 flex flex-col items-center min-w-[100px]">
              <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Mastery</span>
              <span className="text-xl font-black text-white">%{masteryPercentage}</span>
            </div>
            <div className="px-6 py-3 bg-zinc-900/50 rounded-2xl border border-zinc-800 flex flex-col items-center min-w-[100px]">
              <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Skills</span>
              <span className="text-xl font-black text-white">{nodes.length}</span>
            </div>
          </div>
        </div>

        {/* AI Recommendation */}
        {recommendation && recommendation.next_skill_id && (
          <section className="mb-16 relative group">
            <div className="absolute -inset-1 bg-gradient-to-r from-indigo-600 to-blue-600 rounded-3xl blur opacity-20 group-hover:opacity-40 transition duration-1000"></div>
            <div className="relative bg-zinc-900/50 border border-indigo-500/30 rounded-3xl p-8 flex flex-col md:flex-row items-center gap-8 backdrop-blur-xl">
              <div className="w-16 h-16 bg-indigo-500/20 rounded-2xl flex items-center justify-center border border-indigo-500/30 shrink-0">
                <BrainCircuit className="text-indigo-400" size={32} />
              </div>
              <div className="flex-1 text-center md:text-left">
                <div className="flex items-center gap-2 mb-1 justify-center md:justify-start">
                  <span className="text-[10px] font-black uppercase tracking-widest text-indigo-500">AI Önerisi</span>
                  <div className="h-px w-20 bg-indigo-500/10"></div>
                </div>
                <h3 className="text-2xl font-bold text-white mb-2">Sıradaki Hedef: {recommendation.skill_name}</h3>
                <p className="text-zinc-400 text-sm leading-relaxed">{recommendation.reason}</p>
              </div>
              <div className="flex flex-col sm:flex-row gap-4 w-full md:w-auto">
                <button 
                  className="px-8 py-4 bg-indigo-600 hover:bg-indigo-500 text-white rounded-2xl font-black uppercase tracking-widest text-[10px] transition-all flex items-center justify-center gap-2 group/btn shadow-lg shadow-indigo-600/20"
                  onClick={() => router.push(`/workspace`)}
                >
                  Meydan Okumaya Başla
                  <ArrowRight size={14} className="group-hover/btn:translate-x-1 transition-transform" />
                </button>
                <button 
                  className="px-8 py-4 bg-zinc-800 hover:bg-zinc-700 text-white rounded-2xl font-black uppercase tracking-widest text-[10px] transition-all flex items-center justify-center gap-2 group/btn border border-zinc-700"
                  onClick={() => router.push(`/interview`)}
                >
                  Mülakat Odası
                  <BrainCircuit size={14} className="group-hover/btn:scale-110 transition-transform" />
                </button>
              </div>
            </div>
          </section>
        )}

        {/* Skill Nodes Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {nodes.map((node: any) => {
            const userMastery = graph?.user_state?.mastery_states?.[node.skill_id];
            const masteryValue = userMastery?.p_mastery || 0;
            const isMastered = userMastery?.mastery_status === "mastered" || masteryValue > 0.8;

            return (
              <div 
                key={node.skill_id}
                className={`p-8 rounded-[2.5rem] border transition-all duration-500 group relative overflow-hidden ${
                  isMastered 
                    ? 'bg-emerald-500/5 border-emerald-500/20' 
                    : masteryValue > 0 
                      ? 'bg-indigo-500/5 border-indigo-500/20' 
                      : 'bg-zinc-900/30 border-zinc-800 hover:border-zinc-700'
                }`}
              >
                <div className="relative z-10">
                  <div className="flex justify-between items-start mb-6">
                    <div className={`p-3 rounded-2xl border ${
                      isMastered 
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
                    
                    <div className="flex items-center justify-between">
                       <span className="text-[9px] font-black text-zinc-600 uppercase tracking-widest">
                         {node.difficulty} · {node.estimated_hours}H
                       </span>
                       {isMastered ? (
                         <div className="flex items-center gap-1.5 text-emerald-500">
                           <CheckCircle2 size={12} />
                           <span className="text-[9px] font-black uppercase tracking-widest">Mastered</span>
                         </div>
                       ) : (
                         <div className="flex items-center gap-1.5 text-zinc-600">
                           <Circle size={12} />
                           <span className="text-[9px] font-black uppercase tracking-widest">In Progress</span>
                         </div>
                       )}
                    </div>
                  </div>
                </div>

                <div className="absolute -bottom-4 -right-4 opacity-[0.02] group-hover:opacity-[0.05] transition-opacity duration-500">
                  <Target size={120} />
                </div>
              </div>
            );
          })}
        </div>

        {/* Debug View */}
        {debugMode && (
          <div className="mt-20 p-8 bg-zinc-950 border border-red-500/20 rounded-3xl font-mono text-[10px] overflow-x-auto">
            <h4 className="text-red-500 mb-4 font-black uppercase tracking-widest">Debug Console</h4>
            <div className="grid grid-cols-2 gap-8">
              <div>
                <span className="text-zinc-500">Graph State:</span>
                <pre className="text-zinc-400 mt-2">{JSON.stringify(graph, null, 2)}</pre>
              </div>
              <div>
                <span className="text-zinc-500">Recommendation:</span>
                <pre className="text-zinc-400 mt-2">{JSON.stringify(recommendation, null, 2)}</pre>
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="py-12 border-t border-zinc-900/50 text-center text-zinc-600 text-[10px] mt-20 font-black uppercase tracking-widest">
        &copy; 2026 DatascienceTutor AI · Skill Graph v2.4
      </footer>
    </div>
  );
}
