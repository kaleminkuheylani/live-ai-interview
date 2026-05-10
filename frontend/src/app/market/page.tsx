"use client";

import React, { useState, useEffect } from "react";
import Header from "@/components/Header";
import { Coins, Zap, Shield, Rocket, Check, ArrowLeft, Calendar, Star } from "lucide-react";
import { useRouter } from "next/navigation";

export default function MarketPage() {
  const router = useRouter();
  const [session, setSession] = useState<any>(null);
  const [loading, setLoading] = useState<string | null>(null);
  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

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
  }, []);

  const [checkoutHtml, setCheckoutHtml] = useState<string | null>(null);

  const handlePurchase = async (package_id: string) => {
    setLoading(package_id);
    setError(null);
    try {
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/login");
        return;
      }
      const res = await fetch(`${API_URL}/tutor/initialize-payment`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({ package_id })
      });
      const data = await res.json();
      if (res.ok) {
        setCheckoutHtml(data.checkout_form_content);
      } else {
        setError(data.detail || "Ödeme başlatılamadı.");
      }
    } catch (err) {
      setError("Bağlantı hatası.");
    } finally {
      setLoading(null);
    }
  };

  const [error, setError] = useState<string | null>(null);

  const packages = [
    {
      id: "starter",
      name: "Starter",
      duration: "30 Gün",
      price: "Cok Yakında",
      description: "Veri bilimi yolculuğuna AI mentor desteğiyle sağlam bir başlangıç yapın.",
      features: ["Günde 150 AI Kod Doğrulama", "Anlık Teknik Geri Bildirim", "Temel Beceri Takibi", "7/24 Teknik Destek"],
      icon: <Zap className="text-blue-400" />
    },
    {
      id: "master",
      name: "Master",
      duration: "30 Gün",
      price: "Cok Yakında",
      description: "Uzmanlık yolunda canlı mülakat deneyimi ve tam donanımlı AI kapasitesi.",
      features: ["Sınırsız Premium AI Kod Doğrulama", "Sınırsız Canlı Teknik AI Mülakat Seansı(Text generation)", "15+ interview set", "cumulative learning tecnique with ai", "1 Ücretsiz Örnek Seans (Hemen Dene)", "Full Skill Graph & Adaptive Learning", "Kariyer Mentorluğu Desteği"],
      icon: <Shield className="text-purple-500" />,
      popular: true
    }
  ];

  useEffect(() => {
    if (checkoutHtml) {
      const div = document.createElement('div');
      div.innerHTML = checkoutHtml;
      const scripts = div.getElementsByTagName('script');

      for (let i = 0; i < scripts.length; i++) {
        const script = document.createElement('script');
        script.type = 'text/javascript';
        if (scripts[i].src) {
          script.src = scripts[i].src;
        } else {
          script.innerHTML = scripts[i].innerHTML;
        }
        document.body.appendChild(script);
      }
    }
  }, [checkoutHtml]);

  return (
    <div className="min-h-screen bg-black text-zinc-300 font-sans">
      <Header />

      <main className="max-w-7xl mx-auto px-6 py-16">
        <button
          onClick={() => router.back()}
          className="flex items-center gap-2 text-zinc-500 hover:text-white transition-colors mb-12 group"
        >
          <ArrowLeft size={18} className="group-hover:-translate-x-1 transition-transform" />
          <span className="text-sm font-bold uppercase tracking-widest">Geri Dön</span>
        </button>

        <div className="text-center mb-20">
          <div className="flex justify-center mb-6">
            <div className="p-4 bg-blue-500/10 rounded-3xl border border-blue-500/20">
              <Calendar size={48} className="text-blue-500" />
            </div>
          </div>
          <h1 className="text-5xl font-black text-white mb-6 tracking-tight">
            Aylık <span className="bg-gradient-to-r from-blue-400 to-blue-600 bg-clip-text text-transparent">Paketler</span>
          </h1>
          <p className="text-zinc-500 max-w-2xl mx-auto text-lg leading-relaxed">
            Eğitim içeriğimiz her zaman ücretsizdir. Aylık paketler ile yapay zeka mentorluk desteğinden sınırsız faydalanın.
          </p>

          {session?.is_subscribed ? (
            <div className="mt-8 inline-flex items-center gap-3 px-6 py-3 bg-green-500/10 rounded-2xl border border-green-500/20">
              <Star className="text-green-500" size={20} />
              <span className="text-xl font-bold text-white">Aktif Abonelik: {session?.subscription_plan?.toUpperCase()}</span>
              <span className="text-xs text-zinc-500 ml-2">Bitiş: {new Date(session.subscription_expires_at).toLocaleDateString('tr-TR')}</span>
            </div>
          ) : (
            <div className="mt-8 inline-flex items-center gap-3 px-6 py-3 bg-zinc-900 rounded-2xl border border-zinc-800">
              <Coins className="text-blue-500" size={20} />
              <span className="text-xl font-bold text-white">Mevcut Bakiye: {session?.credits || 0} Kredi</span>
            </div>
          )}
        </div>

        <div className="max-w-4xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-8 items-stretch">
          {packages.map((pkg) => (
            <div
              key={pkg.id}
              className={`relative flex flex-col backdrop-blur-xl bg-zinc-900/30 border ${pkg.popular ? 'border-blue-500/50 shadow-2xl shadow-blue-500/10' : 'border-zinc-800/50'} rounded-[3rem] p-10 transition-all hover:scale-[1.02] duration-300`}
            >
              {pkg.popular && (
                <div className="absolute -top-4 left-1/2 -translate-x-1/2 bg-blue-600 text-white text-[10px] font-black uppercase tracking-[0.2em] px-4 py-1.5 rounded-full shadow-lg">
                  En Çok Tercih Edilen
                </div>
              )}

              <div className="text-center">
                <div className="flex justify-center mb-8">
                  <div className="w-16 h-16 bg-zinc-800/50 rounded-3xl flex items-center justify-center border border-zinc-700/30">
                    {pkg.icon}
                  </div>
                </div>

                <h3 className="text-4xl font-black text-white mb-2 tracking-tighter">{pkg.name}</h3>
                <p className="text-blue-500 font-black uppercase tracking-widest text-[10px] mb-6">{pkg.duration} KULLANIM</p>

                <p className="text-zinc-500 text-sm mb-8 leading-relaxed font-medium">{pkg.description}</p>

                <div className="space-y-3 mb-10 text-left">
                  {pkg.features.map((feat, i) => (
                    <div key={i} className="flex items-center gap-3 text-xs text-zinc-400">
                      <div className="p-0.5 bg-blue-500/20 rounded-full">
                        <Check size={12} className="text-blue-500" />
                      </div>
                      {feat}
                    </div>
                  ))}
                </div>

                <div className="mb-12">
                  <div className="inline-flex flex-col items-center">
                    <span className="text-4xl font-black text-white tracking-tighter">{pkg.price}</span>
                    <span className="text-zinc-500 font-bold text-[10px] mt-1 tracking-widest uppercase">AYLIK / KDV DAHİL</span>
                  </div>
                </div>
              </div>

              <button
                onClick={() => handlePurchase(pkg.id)}
                disabled={loading !== null || (session?.is_subscribed && session?.subscription_plan === pkg.id)}
                className={`w-full py-5 rounded-[1.5rem] font-black uppercase tracking-[0.2em] text-[10px] transition-all ${pkg.popular
                  ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-xl shadow-blue-600/30'
                  : 'bg-white text-black hover:bg-zinc-200 shadow-xl shadow-white/5'
                  } disabled:opacity-50 mt-auto`}
              >
                {loading === pkg.id ? "Hazırlanıyor..." : (session?.is_subscribed && session?.subscription_plan === pkg.id ? "Zaten Aktif" : "Hemen Katıl")}
              </button>
            </div>
          ))}
        </div>
      </main>

      <footer className="py-12 border-t border-zinc-900 text-center text-zinc-600 text-xs">
        <p className="mb-2">&copy; 2026 DatascienceTutor AI Market. Güvenli ödeme altyapısı ile korunmaktadır.</p>
        <p className="text-[10px] text-zinc-700 max-w-2xl mx-auto">*Sınırsız paketler platform kalitesini korumak adına Adil Kullanım Kotasına (Günde 1000 işlem / 15 Mülakat) tabidir.</p>
      </footer>

      {checkoutHtml && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/90 backdrop-blur-xl">
          <div className="bg-white rounded-[2.5rem] p-8 w-full max-w-2xl relative shadow-2xl overflow-hidden max-h-[90vh] overflow-y-auto">
            <button
              onClick={() => setCheckoutHtml(null)}
              className="absolute top-6 right-6 text-zinc-400 hover:text-black transition-colors"
            >
              <ArrowLeft size={24} />
            </button>
            <div className="mb-6">
              <h2 className="text-2xl font-black text-black">Güvenli Ödeme</h2>
              <p className="text-zinc-500 text-sm">İşleminiz Iyzico güvencesiyle 256-bit SSL ile korunmaktadır.</p>
            </div>
            <div id="iyzipay-checkout-form" className="responsive"></div>
          </div>
        </div>
      )}
    </div>
  );
}
