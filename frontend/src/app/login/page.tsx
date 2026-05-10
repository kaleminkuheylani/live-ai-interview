'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Mail, ArrowRight, ShieldCheck, Zap, Code, Brain, Lock } from 'lucide-react';

import { useSearchParams } from 'next/navigation';

import { Suspense } from 'react';

function LoginContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [mode, setMode] = useState<'login' | 'register' | 'forgot_password'>(
    (searchParams.get('mode') as 'login' | 'register') || 'login'
  );
  
  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [password, setPassword] = useState('');
  const [step, setStep] = useState<'email' | 'otp' | 'password' | 'password_setup'>('email');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Clear token on login page load to ensure fresh state if they navigated back here
  React.useEffect(() => {
    const token = localStorage.getItem("token");
    const hasToken = token && token !== "null" && token !== "undefined";
    if (hasToken) {
      router.push("/workspace");
    }
  }, [router]);

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000').replace(/\/$/, '');

  const handleNextStep = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_URL}/auth/next-step`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, mode: mode || 'login' }),
      });
      const data = await res.json();
      
      if (res.ok) {
        if (data.next_step === 'password') {
          setStep('password');
        } else {
          // Send OTP
          const otpRes = await fetch(`${API_URL}/auth/send-otp`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email }),
          });
          if (otpRes.ok) {
            setStep('otp');
          } else {
            const otpData = await otpRes.json();
            setError(otpData.detail || 'Kod gönderilemedi.');
          }
        }
      } else {
        setError(data.detail || 'İşlem başarısız.');
      }
    } catch (err) {
      setError('Bağlantı hatası.');
    } finally {
      setLoading(false);
    }
  };

  const handleLoginWithPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (res.ok) {
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user_email', data.user.email);
        router.push('/workspace');
      } else {
        setError(data.detail || 'Giriş başarısız.');
      }
    } catch (err) {
      setError('Bağlantı hatası.');
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_URL}/auth/verify-otp`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, otp }),
      });
      const data = await res.json();
      if (res.ok) {
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user_email', data.user.email);
        if (data.needs_password || mode === 'forgot_password') {
          setStep('password_setup');
        } else {
          router.push('/workspace');
        }
      } else {
        setError(data.detail || 'Geçersiz kod.');
      }
    } catch (err) {
      setError('Bağlantı hatası.');
    } finally {
      setLoading(false);
    }
  };

  const handleSetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_URL}/auth/set-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      if (res.ok) {
        router.push('/workspace');
      } else {
        const data = await res.json();
        setError(data.detail || 'Şifre oluşturulamadı.');
      }
    } catch (err) {
      setError('Bağlantı hatası.');
    } finally {
      setLoading(false);
    }
  };

  const features = [
    { icon: <Brain className="w-5 h-5" />, title: "Muhakeme (Reasoning)", desc: "Mentor AI, kod örneklerini farklı değişkenlerle vererek sizi mantığı kavramaya ve uyarlamaya zorlar." },
    { icon: <Zap className="w-5 h-5" />, title: "Anında Geri Bildirim", desc: "Python kodunuzu anında analiz eder, hataları teşhis eder ve sizi çözüme yaklaştırır." },
    { icon: <Code className="w-5 h-5" />, title: "Gerçek Veri Setleri", desc: "Soyut örnekler yerine gerçek .csv dosyalarıyla pratik yaparak veri bilimine giriş yapın." },
    { icon: <Lock className="w-5 h-5" />, title: "Akademik Gelişim", desc: "Üniversite öğrencileri ve kendi kendine öğrenenler için optimize edilmiş müfredat." },
  ];

  return (
    <div className="min-h-screen flex bg-white font-sans text-slate-900">
      {/* LEFT SIDE: LOGIN */}
      <div className="w-full lg:w-[500px] flex flex-col p-8 lg:p-20 justify-center">
        <div className="mb-10">
          <div className="flex items-center gap-2 mb-8">
            <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-200">
              <ShieldCheck className="text-white w-6 h-6" />
            </div>
            <span className="text-2xl font-bold tracking-tight">DataScience<span className="text-blue-600">Tutor</span></span>
          </div>
          <h2 className="text-4xl font-black mb-3 tracking-tight">
            {mode === 'register' ? 'Hesap Oluştur' : mode === 'forgot_password' ? 'Şifre Sıfırlama' : 'Giriş Yap'}
          </h2>
          <p className="text-slate-500 font-medium leading-relaxed">
            {mode === 'register' 
              ? 'Veri bilimi yolculuğuna başlamak için e-posta adresinizi girin.' 
              : mode === 'forgot_password'
              ? 'Şifrenizi sıfırlamak için e-posta adresinize bir kod göndereceğiz.'
              : 'Yolculuğunuza kaldığınız yerden devam edin.'}
          </p>
        </div>

        <div className="space-y-6">
          {step === 'email' ? (
            <form onSubmit={mode === 'login' ? handleLoginWithPassword : handleNextStep} className="space-y-5">
              <div>
                <label className="block text-xs font-black uppercase tracking-widest text-slate-400 mb-2 ml-1">E-posta Adresi</label>
                <div className="relative">
                  <Mail className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-300" />
                  <input
                    type="email"
                    required
                    placeholder="ornek@email.com"
                    className="w-full pl-12 pr-4 py-4 bg-slate-50 border border-slate-100 rounded-2xl focus:outline-none focus:ring-4 focus:ring-blue-500/10 focus:border-blue-500 transition-all font-medium"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </div>
              </div>

              {mode === 'login' && (
                <div>
                  <label className="block text-xs font-black uppercase tracking-widest text-slate-400 mb-2 ml-1">Şifre</label>
                  <div className="relative">
                    <Lock className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-300" />
                    <input
                      type="password"
                      required
                      placeholder="••••••••"
                      className="w-full pl-12 pr-4 py-4 bg-slate-50 border border-slate-100 rounded-2xl focus:outline-none focus:ring-4 focus:ring-blue-500/10 focus:border-blue-500 transition-all font-medium"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                    />
                  </div>
                  <div className="flex justify-end mt-2">
                    <button
                      type="button"
                      onClick={() => {
                        setMode('forgot_password');
                        setError('');
                      }}
                      className="text-[10px] font-black text-blue-600 hover:text-blue-700 uppercase tracking-widest transition-colors"
                    >
                      Şifremi Unuttum
                    </button>
                  </div>
                </div>
              )}

              {error && <p className="text-red-500 text-sm ml-1 font-bold">{error}</p>}
              
              <button
                disabled={loading}
                className="w-full bg-blue-600 text-white py-4 rounded-2xl font-black uppercase tracking-widest text-xs shadow-xl shadow-blue-600/20 hover:bg-blue-700 hover:shadow-blue-600/30 transition-all flex items-center justify-center gap-3"
              >
                {loading ? 'İşleniyor...' : (mode === 'register' || mode === 'forgot_password' ? 'Kod Gönder' : 'Giriş Yap')}
                <ArrowRight className="w-5 h-5" />
              </button>

              <div className="text-center pt-6 space-y-4">
                <p className="text-[10px] text-zinc-400 leading-relaxed px-4">
                  Devam ederek <a href="/terms" className="text-blue-500 hover:underline">Kullanım Şartları</a> ve <a href="/privacy" className="text-blue-500 hover:underline">KVKK Aydınlatma Metni</a>'ni kabul etmiş sayılırsınız.
                </p>

                {mode === 'login' ? (
                  <button
                    type="button"
                    onClick={() => {
                      setMode('register');
                      setError('');
                    }}
                    className="text-zinc-500 hover:text-blue-600 text-[10px] font-black uppercase tracking-widest transition-colors"
                  >
                    Hesabınız yok mu? <span className="text-blue-500">Kayıt Ol</span>
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() => {
                      setMode('login');
                      setError('');
                    }}
                    className="text-zinc-500 hover:text-blue-600 text-[10px] font-black uppercase tracking-widest transition-colors"
                  >
                    Zaten hesabınız var mı? <span className="text-blue-500">Giriş Yap</span>
                  </button>
                )}
              </div>
            </form>
          ) : step === 'otp' ? (
            <form onSubmit={handleVerifyOtp} className="space-y-6">
              <div>
                <label className="block text-xs font-black uppercase tracking-widest text-slate-400 mb-4 text-center">Doğrulama Kodunu Girin</label>
                <input
                  type="text"
                  required
                  maxLength={6}
                  placeholder="000000"
                  className="w-full px-4 py-5 text-center text-4xl tracking-[12px] font-mono bg-slate-50 border border-slate-100 rounded-2xl focus:outline-none focus:ring-4 focus:ring-blue-500/10 focus:border-blue-500 transition-all"
                  value={otp}
                  onChange={(e) => setOtp(e.target.value)}
                />
                <p className="text-center text-sm text-slate-500 mt-6 font-medium">
                  {email} adresine bir kod gönderdik. <br />
                  <button type="button" onClick={() => setStep('email')} className="text-blue-600 font-bold hover:underline mt-2">E-postayı Değiştir</button>
                </p>
              </div>
              {error && <p className="text-red-500 text-sm text-center font-bold">{error}</p>}
              <button
                disabled={loading}
                className="w-full bg-blue-600 text-white py-4 rounded-2xl font-black uppercase tracking-widest text-xs shadow-xl shadow-blue-600/20 hover:bg-blue-700 hover:shadow-blue-600/30 transition-all"
              >
                {loading ? 'Doğrulanıyor...' : 'Doğrula ve Giriş Yap'}
              </button>
            </form>
          ) : (
            <form onSubmit={handleSetPassword} className="space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-4 text-blue-600">
                  <Lock className="w-5 h-5" />
                  <span className="font-bold text-sm">Hesabınızı Güvenceye Alın</span>
                </div>
                <h2 className="text-2xl font-black mb-2">Şifre Oluşturun</h2>
                <p className="text-slate-500 text-sm mb-6">Bundan sonraki girişlerinizde kullanmak üzere bir şifre belirleyin.</p>

                <label className="block text-xs font-black uppercase tracking-widest text-slate-400 mb-2 ml-1">Yeni Şifre</label>
                <input
                  type="password"
                  required
                  placeholder="••••••••"
                  className="w-full px-4 py-4 bg-slate-50 border border-slate-100 rounded-2xl focus:outline-none focus:ring-4 focus:ring-blue-500/10 focus:border-blue-500 transition-all font-medium"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
              {error && <p className="text-red-500 text-sm ml-1 font-bold">{error}</p>}
              <button
                disabled={loading}
                className="w-full bg-blue-600 text-white py-4 rounded-2xl font-black uppercase tracking-widest text-xs shadow-xl shadow-blue-600/20 hover:bg-blue-700 hover:shadow-blue-600/30 transition-all"
              >
                {loading ? 'Kaydediliyor...' : 'Şifreyi Kaydet ve Başla'}
              </button>
            </form>
          )}

          <div className="pt-4">
            <button
              onClick={() => window.location.href = '/workspace'}
              className="w-full py-4 px-4 border-2 border-dashed border-blue-100 text-blue-600 rounded-2xl hover:bg-blue-50 transition-all font-bold text-xs uppercase tracking-widest flex items-center justify-center gap-3"
            >
              <Zap className="w-4 h-4" />
              Kayıt Olmadan Dene
            </button>
          </div>
        </div>

        <div className="mt-auto pt-8 text-center text-sm text-slate-400">
          Devam ederek <a href="#" className="underline">Kullanım Şartları</a>'nı kabul etmiş sayılırsınız.
        </div>
      </div>

      {/* RIGHT SIDE: FEATURES GUIDE */}
      <div className="hidden lg:flex flex-1 relative bg-[#0f172a] overflow-hidden items-center justify-center p-16">
        {/* Abstract Background Patterns */}
        <div className="absolute top-0 left-0 w-full h-full opacity-30">
          <div className="absolute top-[-10%] right-[-10%] w-[500px] h-[500px] bg-blue-500/20 rounded-full blur-[120px]"></div>
          <div className="absolute bottom-[-10%] left-[-10%] w-[500px] h-[500px] bg-blue-500/20 rounded-full blur-[120px]"></div>
        </div>

        <div className="relative z-10 max-w-xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-sm font-medium mb-8">
            <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse"></span>
            Yapay Zeka Destekli Mentorluk
          </div>

          <h1 className="text-4xl font-black text-white mb-6 leading-tight tracking-tight">
            Veri Bilimine Giriş Yapın, <br /><span className="text-blue-400 italic">Geleceği Projelerle İnşa Edin.</span>
          </h1>

          <div className="grid grid-cols-1 gap-6 mb-12">
            {features.map((f, i) => (
              <div key={i} className="flex gap-4 p-6 rounded-3xl bg-white/5 border border-white/10 hover:bg-white/10 transition-all group hover:scale-[1.02]">
                <div className="w-12 h-12 rounded-2xl bg-blue-500/20 flex items-center justify-center text-blue-400 group-hover:scale-110 transition-transform shadow-lg shadow-blue-500/10">
                  {f.icon}
                </div>
                <div>
                  <h3 className="font-bold text-white mb-1">{f.title}</h3>
                  <p className="text-slate-400 text-sm leading-relaxed">{f.desc}</p>
                </div>
              </div>
            ))}
          </div>

          <div className="p-8 rounded-3xl bg-gradient-to-br from-blue-600 to-blue-800 shadow-2xl shadow-blue-900/50">
            <div className="flex items-center gap-4 mb-6">
              <div className="w-10 h-10 rounded-full bg-white/20 flex items-center justify-center">
                <Brain className="text-white w-6 h-6" />
              </div>
              <p className="text-white font-bold italic text-lg">"Geleceğin veri bilimcilerini yetiştiren akıllı asistanınız."</p>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex -space-x-3">
                {[1, 2, 3, 4].map(i => (
                  <div key={i} className="w-10 h-10 rounded-full border-2 border-blue-600 bg-slate-200 overflow-hidden shadow-lg">
                    <img src={`https://i.pravatar.cc/100?img=${i + 15}`} alt="user" />
                  </div>
                ))}
                <div className="w-10 h-10 rounded-full border-2 border-blue-600 bg-blue-400 flex items-center justify-center text-[10px] text-white font-black">
                  +1K
                </div>
              </div>
              <span className="text-blue-100 text-xs font-black uppercase tracking-widest">Öğrencilere Katıl</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <Suspense fallback={<div className="min-h-screen bg-black flex items-center justify-center text-white font-black uppercase tracking-widest text-xs">Yükleniyor...</div>}>
      <LoginContent />
    </Suspense>
  );
}
