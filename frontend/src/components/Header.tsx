'use client';
import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { LogOut, User, ShieldCheck, Zap, Coins, Star } from 'lucide-react';

export default function Header() {
  const router = useRouter();
  const [session, setSession] = useState<any>(null);

  const fetchStatus = async () => {
    try {
      const token = localStorage.getItem('token');
      if (!token) return;
      
      const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
      const res = await fetch(`${API_URL}/tutor/status`, {
        headers: { "Authorization": `Bearer ${token}` }
      });
      const data = await res.json();
      if (res.ok) {
        setSession(data.session);
      }
    } catch (err) {
      console.error("Header status fetch failed:", err);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  return (
    <header className="h-16 border-b border-zinc-800 bg-black/50 backdrop-blur-md flex items-center justify-between px-8 sticky top-0 z-50">
      <div
        className="flex items-center gap-2 cursor-pointer"
        onClick={() => router.push('/workspace')}
      >
        <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center shadow-lg shadow-blue-500/20">
          <ShieldCheck className="text-white w-5 h-5" />
        </div>
        <span className="text-lg font-bold tracking-tight text-white">DataScience<span className="text-blue-500">Tutor</span></span>
      </div>

      <div className="flex items-center gap-6">
        <button
          onClick={() => router.push('/market')}
          className="text-[10px] font-black uppercase tracking-widest text-zinc-400 hover:text-blue-400 transition-colors"
        >
          Market
        </button>
        <button
          onClick={() => router.push('/interview')}
          className="flex items-center gap-2 text-[10px] font-black uppercase tracking-widest text-indigo-400 hover:text-indigo-300 transition-colors px-3 py-1 bg-indigo-500/10 border border-indigo-500/20 rounded-full"
        >
          <ShieldCheck size={12} className="fill-indigo-500/20" />
          Skill Graph & Interview
        </button>

        {session ? (
          <div className="flex items-center gap-4">
            {/* Credit / Subscription Badge */}
            {session.is_subscribed ? (
              <div className="flex items-center gap-2 px-3 py-1 bg-green-500/10 border border-green-500/20 rounded-full">
                <Star size={12} className="text-green-500 fill-green-500" />
                <span className="text-[9px] font-black uppercase tracking-widest text-green-400">Master</span>
              </div>
            ) : (
              <div className="flex items-center gap-2 px-3 py-1 bg-zinc-900 border border-zinc-800 rounded-full">
                <Coins size={12} className="text-blue-500" />
                <span className="text-[9px] font-black uppercase tracking-widest text-zinc-400">{session.credits} Kredi</span>
              </div>
            )}

            <div 
              onClick={() => router.push('/profile')}
              className="flex items-center gap-2 px-3 py-1.5 bg-zinc-900 rounded-full border border-zinc-800 hover:border-zinc-700 cursor-pointer transition-all"
            >
              <div className="w-5 h-5 rounded-full bg-blue-500/20 flex items-center justify-center">
                <User size={12} className="text-blue-400" />
              </div>
              <span className="text-[10px] font-bold text-zinc-300 uppercase tracking-widest truncate max-w-[100px]">
                {session.email || "Profil"}
              </span>
            </div>

            <button
              onClick={handleLogout}
              className="flex items-center gap-2 text-zinc-500 hover:text-red-400 transition-colors group"
            >
              <LogOut size={16} className="group-hover:translate-x-0.5 transition-transform" />
              <span className="text-[10px] font-black uppercase tracking-widest">Çıkış</span>
            </button>
          </div>
        ) : (
          <button
            onClick={() => router.push('/login?mode=register')}
            className="flex items-center gap-2 py-2.5 px-6 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-[10px] font-black uppercase tracking-widest transition-all shadow-xl shadow-blue-600/20 active:scale-95"
          >
            <Zap size={14} /> Kayıt Ol
          </button>
        )}
      </div>
    </header>
  );
}
