"use client";
import React, { useState, useEffect } from "react";
import Header from "@/components/Header";
import { User, Mail, Shield, Calendar, Trash2, ArrowLeft, Star, Coins } from "lucide-react";
import { useRouter } from "next/navigation";

export default function ProfilePage() {
  const router = useRouter();
  const [session, setSession] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deleteConfirm, setDeleteConfirm] = useState(false);

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

  const fetchStatus = async () => {
    try {
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/login");
        return;
      }
      const res = await fetch(`${API_URL}/tutor/status`, {
        headers: { "Authorization": `Bearer ${token}` }
      });
      const data = await res.json();
      if (res.ok) {
        setSession(data.session);
      } else {
        setError("Oturum bilgileri alınamadı.");
      }
    } catch (err) {
      setError("Bağlantı hatası.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleDeleteAccount = async () => {
    try {
      const token = localStorage.getItem("token");
      const res = await fetch(`${API_URL}/tutor/delete-account`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        localStorage.removeItem("token");
        window.location.href = "/";
      } else {
        alert("Hesap silinemedi. Lütfen tekrar deneyin.");
      }
    } catch (err) {
      alert("Bağlantı hatası.");
    }
  };

  if (loading) return <div className="min-h-screen bg-black flex items-center justify-center text-white">Yükleniyor...</div>;

  return (
    <div className="min-h-screen bg-black text-zinc-300 font-sans">
      <Header />
      
      <main className="max-w-4xl mx-auto px-6 py-16">
        <button 
          onClick={() => router.back()}
          className="flex items-center gap-2 text-zinc-500 hover:text-white transition-colors mb-12 group"
        >
          <ArrowLeft size={18} className="group-hover:-translate-x-1 transition-transform" />
          <span className="text-sm font-black uppercase tracking-widest">Geri Dön</span>
        </button>

        <div className="space-y-8">
          <div className="flex items-center gap-6 mb-12">
            <div className="w-24 h-24 bg-blue-600 rounded-[2rem] flex items-center justify-center shadow-2xl shadow-blue-600/20">
              <User size={48} className="text-white" />
            </div>
            <div>
              <h1 className="text-4xl font-black text-white tracking-tight">{session?.email?.split('@')[0].toUpperCase()}</h1>
              <p className="text-zinc-500 flex items-center gap-2 mt-1">
                <Mail size={14} /> {session?.email}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Subscription Status */}
            <div className="p-8 bg-zinc-900/30 border border-zinc-800 rounded-[2.5rem] relative overflow-hidden group">
              <div className="absolute top-0 right-0 p-6 opacity-5 group-hover:opacity-10 transition-opacity">
                <Shield size={80} />
              </div>
              <h3 className="text-xs font-black uppercase tracking-[0.2em] text-zinc-500 mb-6">Abonelik Türü</h3>
              {session?.is_subscribed ? (
                <div className="space-y-4">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-green-500/10 rounded-xl flex items-center justify-center text-green-500">
                      <Star size={20} className="fill-green-500/20" />
                    </div>
                    <div>
                      <div className="text-xl font-black text-white uppercase tracking-tight">{session.subscription_plan} Tier</div>
                      <div className="text-[10px] text-green-500 font-black uppercase tracking-widest flex items-center gap-1 mt-0.5">
                        <Calendar size={10} /> Aktif Abonelik
                      </div>
                    </div>
                  </div>
                  <p className="text-xs text-zinc-500 leading-relaxed">
                    Sınırsız AI mentorluk ve live interview haklarınız tanımlı. Keyfini çıkarın!
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-zinc-800 rounded-xl flex items-center justify-center text-zinc-500">
                      <Shield size={20} />
                    </div>
                    <div>
                      <div className="text-xl font-black text-white uppercase tracking-tight">Free Tier</div>
                      <div className="text-[10px] text-zinc-500 font-black uppercase tracking-widest mt-0.5">Ücretsiz Üyelik</div>
                    </div>
                  </div>
                  <button 
                    onClick={() => router.push('/market')}
                    className="w-full py-3 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-[10px] font-black uppercase tracking-widest transition-all"
                  >
                    Yükselt
                  </button>
                </div>
              )}
            </div>

            {/* Credits Info */}
            <div className="p-8 bg-zinc-900/30 border border-zinc-800 rounded-[2.5rem] relative overflow-hidden group">
              <div className="absolute top-0 right-0 p-6 opacity-5 group-hover:opacity-10 transition-opacity">
                <Coins size={80} />
              </div>
              <h3 className="text-xs font-black uppercase tracking-[0.2em] text-zinc-500 mb-6">Mevcut Bakiye</h3>
              <div className="flex items-center gap-4">
                <div className="text-5xl font-black text-white tracking-tighter">
                  {session?.is_subscribed ? "∞" : session?.credits || 0}
                </div>
                <div className="flex flex-col">
                  <span className="text-[10px] font-black uppercase tracking-widest text-blue-500">Kredi</span>
                  <span className="text-[10px] text-zinc-500 font-medium">Kullanıma Hazır</span>
                </div>
              </div>
              <p className="text-[10px] text-zinc-600 mt-6 leading-relaxed">
                {session?.is_subscribed ? "Premium aboneliğiniz ile tüm özellikler sınırsızdır." : "AI doğrulamaları için kredi kullanılır."}
              </p>
            </div>
          </div>

          {/* Account Management */}
          <div className="pt-12 border-t border-zinc-900">
            <h3 className="text-lg font-bold text-white mb-6">Hesap Yönetimi</h3>
            {!deleteConfirm ? (
              <button 
                onClick={() => setDeleteConfirm(true)}
                className="flex items-center gap-2 text-red-500/50 hover:text-red-500 text-[10px] font-black uppercase tracking-widest transition-colors"
              >
                <Trash2 size={14} /> Hesabımı Sil
              </button>
            ) : (
              <div className="p-6 bg-red-500/10 border border-red-500/20 rounded-2xl">
                <p className="text-sm text-red-500 font-bold mb-4">Hesabınızı silmek istediğinizden emin misiniz? Tüm verileriniz kalıcı olarak silinecektir.</p>
                <div className="flex gap-4">
                  <button 
                    onClick={handleDeleteAccount}
                    className="px-6 py-2 bg-red-600 text-white rounded-lg text-[10px] font-black uppercase tracking-widest"
                  >
                    Evet, Sil
                  </button>
                  <button 
                    onClick={() => setDeleteConfirm(false)}
                    className="px-6 py-2 bg-zinc-800 text-white rounded-lg text-[10px] font-black uppercase tracking-widest"
                  >
                    Vazgeç
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
