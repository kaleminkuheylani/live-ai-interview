"use client";
import React, { useState, useEffect } from "react";
import TasksFeed from "@/components/TasksFeed";
import Header from "@/components/Header";
import { Sparkles, Trophy, BookOpen, GraduationCap, Brain, Coins, ShoppingCart } from "lucide-react";
import { useRouter } from "next/navigation";

export default function WorkspacePage() {
  const [session, setSession] = useState<any>(null);
  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
  const router = useRouter();

  const fetchStatus = async () => {
    try {
      const token = localStorage.getItem("token");
      const res = await fetch(`${API_URL}/tutor/status`, {
        headers: token ? { "Authorization": `Bearer ${token}` } : {}
      });
      const data = await res.json();
      setSession(data.session);
    } catch (err) {
      console.error("Failed to fetch session:", err);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, [API_URL, router]);

  return (
    <div className="min-h-screen bg-black text-zinc-300 flex flex-col font-sans selection:bg-blue-500/30">
      <Header />
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-12">
        {/* Welcome Hero */}
        <section className="mb-12 relative overflow-hidden bg-gradient-to-br from-zinc-900 to-black border border-zinc-800 rounded-3xl p-8 shadow-2xl">
          <div className="absolute top-0 right-0 p-8 opacity-20">
            <GraduationCap size={120} className="text-blue-500" />
          </div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-blue-500 mb-4">
              <Sparkles size={20} className="fill-current" />
              <span className="text-xs font-bold uppercase tracking-[0.2em]">Hoş Geldin, {session?.email?.split('@')[0] || "Veri Bilimci"}</span>
            </div>
            <h1 className="text-4xl font-extrabold text-white mb-4 tracking-tight">
              Veri Bilimi ve Yapay Zeka <span className="bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent text-5xl">Yolculuğuna Başla</span>
            </h1>
            <p className="text-zinc-400 max-w-2xl text-lg leading-relaxed mb-6">
              Notebook yapımız güncellendi! Artık tüm adımları serbestçe keşfedebilir, mentorun katı kuralları altında veri bilimi yeteneklerini geliştirebilirsin.
            </p>

            <div className="flex items-center gap-2 text-zinc-500 text-sm font-medium mb-8 p-3 bg-zinc-900/50 rounded-xl border border-zinc-800 w-fit">
              <Brain size={16} className="text-purple-500" />
              <span>AI Analizi: <span className="italic text-zinc-300">"{session?.ai_impressions || "Henüz bir analiz yapılmadı."}"</span></span>
            </div>

            <div className="flex gap-8">
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest mb-1">Tecrübe Puanı</span>
                <div className="flex items-center gap-2">
                  <Trophy className="text-yellow-500" size={16} />
                  <span className="text-xl font-bold text-white">{session?.experience_points?.toLocaleString() || 0} XP</span>
                </div>
              </div>
              <div className="w-px h-10 bg-zinc-800" />
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest mb-1">E-Posta</span>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-blue-500" />
                  <span className="text-xl font-bold text-white">{session?.email || "Misafir"}</span>
                </div>
              </div>
              <div className="w-px h-10 bg-zinc-800" />
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest mb-1">Bakiye</span>
                <div className="flex items-center gap-3">
                  <div className="flex items-center gap-2">
                    <Coins className="text-amber-500" size={16} />
                    <span className="text-xl font-bold text-white">{session?.credits || 0} Kredi</span>
                  </div>
                  <button
                    onClick={() => router.push('/market')}
                    className="flex items-center gap-2 px-3 py-1 bg-amber-500/10 hover:bg-amber-500/20 text-amber-500 border border-amber-500/30 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all"
                  >
                    <ShoppingCart size={12} /> Satın Al
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Content Section */}
        <div className="max-w-4xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h2 className="text-2xl font-black text-white tracking-tight mb-1">Eğitim Modülleri</h2>
              <p className="text-zinc-500 text-sm">Notebook formatında hazırlanmış, uygulamalı veri bilimi eğitimleri.</p>
            </div>
            <div className="px-4 py-2 bg-zinc-900/50 rounded-xl border border-zinc-800 text-xs text-zinc-400 font-medium italic">
              Seviye Bazlı İlerleme Aktif
            </div>
          </div>

          <TasksFeed />
        </div>
      </main>

      <footer className="py-8 border-t border-zinc-900 text-center text-zinc-600 text-xs">
        &copy; 2026 DatascienceTutor AI. Tüm hakları saklıdır.
      </footer>
    </div>
  );
}