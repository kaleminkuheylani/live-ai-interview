import type { Metadata } from "next";
import Header from "@/components/Header";
import {
  Code, BarChart3, Network, Brain, Rocket, ChevronRight,
  Layers, Zap, Users, ShieldCheck, Mail, CheckCircle2, XCircle, Target
} from "lucide-react";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Sınırsız Live AI Interview & Data Science Practice | DataScienceTutor",
  description:
    "The best interactive platform for unlimited live data science interviews and skill gap analysis. Practice with an AI mentor that evaluates your reasoning and code in real-time.",
  keywords: [
    "sınırsız live ai interview",
    "data science interview preparation online",
    "python data science practice platform",
    "AI data science tutor",
    "data science skill gap analysis",
    "learn data science with AI mentor",
    "data science mock interview online",
    "AI powered data science learning",
    "data science skill assessment platform",
    "python data science projects online",
    "data science interview practice platform",
    "veri bilimi mülakat hazırlık",
    "yapay zeka destekli veri bilimi eğitimi",
    "live interview simulation AI",
  ],
  alternates: {
    canonical: "https://datasciencetutor.cloud",
  },
  openGraph: {
    title: "Sınırsız Live AI Interview & Data Science Practice | DataScienceTutor",
    description:
      "Interactive AI interview environment. Master data science with real-time feedback and unlimited simulations.",
    url: "https://datasciencetutor.cloud",
    images: [{ url: "/hero.png", width: 1200, height: 630 }],
  },
};

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-black text-white selection:bg-blue-500/30 font-sans overflow-x-hidden">

      <Header />

      <main>
        {/* --- Hero Section --- */}
        <section className="relative pt-32 pb-20 overflow-hidden" aria-label="Hero">
          <div
            className="absolute inset-0 z-[-1] opacity-10"
            style={{
              backgroundImage: `radial-gradient(#3b82f6 1px, transparent 1px)`,
              backgroundSize: "30px 30px",
            }}
          />
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[600px] bg-blue-600/5 blur-[140px] rounded-full -z-10" />

          <div className="max-w-7xl mx-auto px-6 text-center relative">
            <div className="inline-flex items-center gap-4 mb-8">
              <div className="inline-flex items-center gap-2 px-5 py-2 rounded-full bg-blue-600/10 border border-blue-500/20 animate-pulse">
                <ShieldCheck size={14} className="text-blue-500" />
                <span className="text-[10px] font-black uppercase tracking-[0.3em] text-blue-400">
                  AI Live Interview
                </span>
              </div>
              <div className="inline-flex items-center gap-2 px-5 py-2 rounded-full bg-indigo-600/10 border border-indigo-500/20">
                <Network size={14} className="text-indigo-500" />
                <span className="text-[10px] font-black uppercase tracking-[0.3em] text-indigo-400">
                  AI Curriculum
                </span>
              </div>
            </div>

            <h1 className="text-6xl md:text-9xl font-black tracking-tighter mb-10 leading-[0.9]">
              Veri Bilimi <br />
              <span className="bg-gradient-to-r from-blue-400 to-indigo-600 bg-clip-text text-transparent">
                Yol Haritan
              </span>
            </h1>

            <p className="text-xl md:text-2xl text-zinc-500 max-w-3xl mx-auto mb-6 font-medium leading-relaxed">
              <strong>AI-Driven Curriculum</strong> ile beceri ağacını geliştir, <strong>Live AI Interviews</strong> ile mülakatlara hazır ol. Uçtan uca veri bilimi kariyer platformu.
            </p>
            <p className="text-base text-zinc-600 max-w-2xl mx-auto mb-16 leading-relaxed">
              Öğrenme, uygulama ve mülakat simülasyonu tek bir platformda. AI Mentorunuz her adımda yanınızda, kodunuzu analiz ediyor ve teknik derinliğinizi artırıyor.
            </p>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-6 mb-24">
              <Link
                href="/login?mode=register"
                className="w-full sm:w-auto px-12 py-6 bg-blue-600 hover:bg-blue-500 text-white rounded-2xl font-black uppercase tracking-[0.2em] text-[11px] transition-all shadow-xl shadow-blue-600/20 hover:-translate-y-1 active:scale-95 text-center"
              >
                Hemen Başla
              </Link>
              <Link
                href="/interview"
                className="w-full sm:w-auto px-12 py-6 bg-zinc-900 hover:bg-zinc-800 text-white border border-zinc-800 rounded-2xl font-black uppercase tracking-[0.2em] text-[11px] transition-all hover:-translate-y-1 active:scale-95 text-center"
              >
                Mülakat Hub'ı Keşfet
              </Link>
            </div>

            {/* Live Interview Dashboard Preview */}
            <div className="max-w-5xl mx-auto relative group">
              <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-[2.5rem] blur opacity-20 group-hover:opacity-40 transition duration-1000"></div>
              <div className="relative bg-zinc-900/50 border border-zinc-800 rounded-[2rem] p-2 shadow-2xl backdrop-blur-xl overflow-hidden">
                <div className="bg-[#0d1117] rounded-[1.6rem] overflow-hidden flex h-[500px]">
                  {/* Chat Area */}
                  <div className="w-[300px] border-r border-zinc-800 flex flex-col hidden md:flex">
                    <div className="p-4 border-b border-zinc-800 bg-zinc-900/50 text-[10px] font-black uppercase tracking-widest text-zinc-500 flex items-center gap-2">
                      <Brain size={14} className="text-blue-500" /> Interview Stream
                    </div>
                    <div className="p-6 space-y-4 overflow-hidden">
                      <div className="bg-zinc-800/50 p-3 rounded-xl rounded-tl-none border border-zinc-700/50 text-[11px] text-zinc-300">
                        "Harika bir başlangıç. Peki, kullandığın bu random forest modelinin varyansını azaltmak için ne yapabilirsin?"
                      </div>
                      <div className="bg-blue-600 p-3 rounded-xl rounded-tr-none text-[11px] text-white self-end">
                        "Hyperparameter tuning veya pruning uygulayabilirim."
                      </div>
                      <div className="bg-zinc-800/50 p-3 rounded-xl rounded-tl-none border border-zinc-700/50 text-[11px] text-zinc-300">
                        "Kesinlikle! Peki, 'max_depth' parametresi overfitting riskini nasıl etkiler?"
                      </div>
                    </div>
                  </div>
                  {/* Editor Area */}
                  <div className="flex-1 flex flex-col">
                    <div className="h-10 bg-zinc-800/30 flex items-center px-6 justify-between border-b border-zinc-800">
                      <div className="flex gap-2">
                        <div className="w-2.5 h-2.5 rounded-full bg-red-500/50" />
                        <div className="w-2.5 h-2.5 rounded-full bg-yellow-500/50" />
                        <div className="w-2.5 h-2.5 rounded-full bg-green-500/50" />
                      </div>
                      <span className="text-[9px] font-black text-zinc-500 uppercase tracking-widest flex items-center gap-2">
                        <Code size={12} /> random_forest_analysis.py
                      </span>
                    </div>
                    <div className="p-8 text-left font-mono text-sm leading-relaxed overflow-hidden">
                      <div className="flex gap-4">
                        <span className="text-zinc-700 select-none">1</span>
                        <p><span className="text-purple-400">from</span> sklearn.ensemble <span className="text-purple-400">import</span> RandomForestClassifier</p>
                      </div>
                      <div className="flex gap-4">
                        <span className="text-zinc-700 select-none">2</span>
                        <p>model = RandomForestClassifier(n_estimators=<span className="text-blue-400">100</span>)</p>
                      </div>
                      <div className="flex gap-4">
                        <span className="text-zinc-700 select-none">3</span>
                        <p>model.fit(X_train, y_train)</p>
                      </div>
                      <div className="flex gap-4">
                        <span className="text-zinc-700 select-none">4</span>
                        <p className="text-emerald-400"># AI is analyzing your code performance...</p>
                      </div>
                    </div>
                    <div className="mt-auto p-4 border-t border-zinc-800 bg-zinc-950/50 flex items-center justify-between px-8">
                      <div className="flex items-center gap-3">
                        <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></div>
                        <span className="text-[9px] font-black uppercase text-zinc-500 tracking-widest">AI Mentor: Active</span>
                      </div>
                      <div className="px-4 py-2 bg-blue-600 rounded-lg text-[10px] font-black uppercase tracking-widest">Next Step</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* --- Rakip Analizi / Karşılaştırma --- */}
        <section className="py-32 relative" aria-label="Rakip Karşılaştırması">
          <div className="max-w-7xl mx-auto px-6">
            <div className="text-center mb-20">
              <div className="inline-flex items-center gap-2 px-3 py-1 bg-zinc-900 border border-zinc-800 rounded-full mb-6">
                <Rocket size={14} className="text-blue-500" />
                <span className="text-[10px] font-black uppercase tracking-widest text-zinc-500">Neden Biz?</span>
              </div>
              <h2 className="text-4xl md:text-6xl font-black tracking-tighter mb-6">
                Rakipsiz Bir <span className="text-blue-500">Deneyim</span>
              </h2>
              <p className="text-zinc-500 text-lg max-w-2xl mx-auto">
                Geleneksel platformlar sadece soru sorar. Biz mülakatı bizzat yaşatırız.
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full border-collapse">
                <thead>
                  <tr className="border-b border-zinc-800">
                    <th className="py-8 px-6 text-left text-sm font-black uppercase tracking-widest text-zinc-500">Özellikler</th>
                    <th className="py-8 px-6 text-center text-sm font-black uppercase tracking-widest text-white bg-blue-600/10 rounded-t-3xl border-x border-t border-blue-500/20">DataScienceTutor (Master)</th>
                    <th className="py-8 px-6 text-center text-sm font-black uppercase tracking-widest text-zinc-600">LeetCode Premium</th>
                    <th className="py-8 px-6 text-center text-sm font-black uppercase tracking-widest text-zinc-600">DataCamp / Coursera</th>
                  </tr>
                </thead>
                <tbody className="text-sm font-medium">
                  {[
                    { f: "Sınırsız Canlı AI Mülakatı", dst: true, trad: false, video: false },
                    { f: "Gerçek Zamanlı Kod Analizi", dst: true, trad: "Kısıtlı", video: false },
                    { f: "Kavramsal Tartışma (Why/How)", dst: true, trad: false, video: false },
                    { f: "Kişiselleştirilmiş Öğrenme Ağacı", dst: true, trad: false, video: "Kısıtlı" },
                    { f: "Aylık Maliyet (Yaklaşık)", dst: "₺2.499", trad: "~$35 (~₺1.150)", video: "~$49 (~₺1.600)" },
                  ].map((row, i) => (
                    <tr key={i} className="border-b border-zinc-900 group">
                      <td className="py-6 px-6 text-zinc-400 group-hover:text-white transition-colors">{row.f}</td>
                      <td className="py-6 px-6 text-center bg-blue-600/5 border-x border-blue-500/10 font-bold text-white">
                        {row.dst === true ? <CheckCircle2 className="mx-auto text-blue-500" size={20} /> : row.dst}
                      </td>
                      <td className="py-6 px-6 text-center text-zinc-600">
                        {row.trad === true ? <CheckCircle2 className="mx-auto text-zinc-800" size={20} /> : row.trad === false ? <XCircle className="mx-auto text-zinc-800" size={20} /> : row.trad}
                      </td>
                      <td className="py-6 px-6 text-center text-zinc-600">
                        {row.video === true ? <CheckCircle2 className="mx-auto text-zinc-800" size={20} /> : row.video === false ? <XCircle className="mx-auto text-zinc-800" size={20} /> : row.video}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="text-[10px] text-zinc-600 mt-6 text-right italic">* Fiyatlar 2026 yılı global liste fiyatları ve ortalama döviz kuru baz alınarak bilgilendirme amaçlı hesaplanmıştır.</p>
            </div>
          </div>
        </section>

        {/* --- Kimin İçin Uygun? --- */}
        <section className="py-32 bg-zinc-950/50 border-y border-zinc-900" aria-label="Hedef Kitle">
          <div className="max-w-7xl mx-auto px-6">
            <div className="text-center mb-20">
              <h2 className="text-4xl md:text-6xl font-black tracking-tighter mb-6">
                Who Is This For?
              </h2>
              <p className="text-zinc-500 text-lg">
                Our platform provides comprehensive <strong>data science skill gap analysis</strong> and <strong>interview preparation</strong> for everyone.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
              {[
                {
                  title: "Mülakat Adayları",
                  desc: "FAANG ve global teknoloji şirketlerinin mülakat formatında pratik yapın.",
                  icon: <Target size={24} />,
                },
                {
                  title: "Kariyer Değiştirenler",
                  desc: "Veri bilimi dünyasına hızlı giriş yapmak isteyen profesyoneller.",
                  icon: <Users size={24} />,
                },
                {
                  title: "Veri Analisti Adayları",
                  desc: "Pandas, NumPy ve görselleştirme araçlarını uygulamalı öğrenmek isteyenler.",
                  icon: <BarChart3 size={24} />,
                },
                {
                  title: "Staff Engineer Adayları",
                  desc: "Teknik derinlik ve mimari kararlar üzerinde AI mentor ile tartışın.",
                  icon: <Code size={24} />,
                },
              ].map((item, i) => (
                <div
                  key={i}
                  className="p-8 bg-zinc-900/30 border border-zinc-800 rounded-3xl hover:border-blue-500/50 transition-all group"
                >
                  <div className="w-12 h-12 bg-zinc-800 rounded-xl flex items-center justify-center mb-6 text-blue-500 group-hover:scale-110 transition-transform">
                    {item.icon}
                  </div>
                  <h3 className="text-xl font-bold mb-4">{item.title}</h3>
                  <p className="text-zinc-500 text-sm leading-relaxed">{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* --- Nasıl Çalışır? --- */}
        <section id="nasil-calisir" className="py-32" aria-label="Nasıl Çalışır">
          <div className="max-w-7xl mx-auto px-6">
            <div className="text-center mb-24">
              <h2 className="text-4xl md:text-6xl font-black mb-6 tracking-tighter text-white">
                How It Works
              </h2>
              <p className="text-zinc-500 text-lg">
                Kurulum yok. Tarayıcını aç, <strong>online AI interview environment</strong>'ında mülakata başla.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-16 relative">
              <div className="flex flex-col items-center text-center group">
                <div className="w-20 h-20 bg-zinc-900 border border-zinc-800 rounded-3xl flex items-center justify-center mb-8 group-hover:bg-blue-600 transition-all duration-500 shadow-xl">
                  <BarChart3 className="text-blue-500 group-hover:text-white" size={32} />
                </div>
                <h3 className="text-2xl font-bold mb-4">1. Bir Konu Seç</h3>
                <p className="text-zinc-500 leading-relaxed max-w-[250px]">
                  İstatistik, ML, Derin Öğrenme veya Veri Manipülasyonu konularından birini seçin.
                </p>
              </div>

              <div className="flex flex-col items-center text-center group">
                <div className="w-20 h-20 bg-zinc-900 border border-zinc-800 rounded-3xl flex items-center justify-center mb-8 group-hover:bg-purple-600 transition-all duration-500 shadow-xl">
                  <Brain className="text-purple-500 group-hover:text-white" size={32} />
                </div>
                <h3 className="text-2xl font-bold mb-4">2. AI Mentor ile Tartış</h3>
                <p className="text-zinc-500 leading-relaxed max-w-[250px]">
                  AI size sorular sorar, kodunuzu denetler ve "Neden?" diye sorarak teknik derinliğinizi ölçer.
                </p>
              </div>

              <div className="flex flex-col items-center text-center group">
                <div className="w-20 h-20 bg-zinc-900 border border-zinc-800 rounded-3xl flex items-center justify-center mb-8 group-hover:bg-emerald-600 transition-all duration-500 shadow-xl">
                  <CheckCircle2 className="text-emerald-500 group-hover:text-white" size={32} />
                </div>
                <h3 className="text-2xl font-bold mb-4">3. Skill Graph Gelişimi</h3>
                <p className="text-zinc-500 leading-relaxed max-w-[250px]">
                  Mülakat başarılarınız beceri ağacınıza yansır ve eksiklerinizi anlık olarak takip edersiniz.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* --- FAQ --- */}
        <section className="py-32 bg-zinc-950/30 border-t border-zinc-900" aria-label="Sıkça Sorulan Sorular">
          <div className="max-w-4xl mx-auto px-6">
            <div className="text-center mb-20">
              <h2 className="text-4xl md:text-5xl font-black tracking-tight">
                Sıkça Sorulan Sorular
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {[
                {
                  q: "Sınırsız mülakat hakkı ne demek?",
                  a: "Master Tier aboneleri için AI mülakat oturumlarında herhangi bir kredi veya adet sınırı yoktur. Dilediğiniz kadar pratik yapabilirsiniz.",
                },
                {
                  q: "Hangi dilleri destekliyorsunuz?",
                  a: "Şu an için Python odaklı veri bilimi, makine öğrenmesi ve veri mühendisliği mülakatlarına odaklanıyoruz.",
                },
                {
                  q: "Mülakatlar ne kadar zor?",
                  a: "Başlangıç seviyesinden başlayıp, mülakat/egzersizler ilerledikçe Staff Engineer seviyesine kadar zorlaşan dinamik bir yapıdadır.Bir mufredat tekniğiyle hazırlanmıstır.",
                },
                {
                  q: "Aboneliğimi istediğim zaman iptal edebilir miyim?",
                  a: "Evet. Hiçbir taahhüt yok. İstediğiniz an tek tıkla aboneliğinizi iptal edebilirsiniz.",
                },
              ].map((faq, i) => (
                <div
                  key={i}
                  className="p-8 bg-zinc-900/40 border border-zinc-800 rounded-3xl hover:bg-zinc-900 transition-colors"
                >
                  <h4 className="text-lg font-bold mb-4 text-white">{faq.q}</h4>
                  <p className="text-zinc-500 leading-relaxed text-sm">{faq.a}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* --- Final CTA --- */}
        <section className="py-40 relative overflow-hidden" aria-label="Kayıt ol">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-full bg-blue-600/5 blur-[120px] rounded-full -z-10" />
          <div className="max-w-5xl mx-auto px-6 text-center">
            <h2 className="text-6xl md:text-8xl font-black mb-10 tracking-tighter text-white">
              Sektörün En İyisi <br /> Olmaya Hazır Mısın?
            </h2>
            <p className="text-zinc-400 text-xl mb-16 max-w-xl mx-auto leading-relaxed">
              Düzinelerce canlı mülakat simülasyonu ile özgüveninizi artırın ve teknik eksiklerinizi kapatın.
            </p>
            <Link
              href="/login?mode=register"
              className="inline-flex items-center gap-4 px-16 py-8 bg-white text-black rounded-[2.5rem] font-black uppercase tracking-[0.2em] text-xs hover:bg-zinc-200 transition-all hover:scale-105 active:scale-95 group"
            >
              Master Tier'a Katıl{" "}
              <ChevronRight
                size={18}
                className="group-hover:translate-x-1.5 transition-transform"
              />
            </Link>
          </div>
        </section>
      </main>

      <footer className="py-24 border-t border-zinc-900 bg-black relative">
        <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 md:grid-cols-4 gap-16 text-left">
          <div className="col-span-1 md:col-span-2">
            <div className="flex items-center gap-3 mb-8">
              <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-600/20">
                <Rocket className="text-white w-6 h-6" />
              </div>
              <span className="text-2xl font-bold tracking-tight text-white">
                DataScience<span className="text-blue-500">Tutor</span>
              </span>
            </div>
            <p className="text-zinc-500 max-w-sm text-sm leading-relaxed mb-8">
              Türkiye&apos;nin mühendis adayları için özel olarak tasarlanmış, AI mülakat odaklı ve proje destekli tek{" "}
              <strong>data science</strong> ekosistemi.
            </p>
            <div className="flex gap-4">
              <div className="w-10 h-10 rounded-full bg-zinc-900 flex items-center justify-center border border-zinc-800 hover:border-blue-500 transition-colors cursor-pointer group">
                <Mail className="text-zinc-500 group-hover:text-blue-500" size={18} />
              </div>
            </div>
          </div>

          <div>
            <h4 className="text-white font-black uppercase tracking-[0.2em] text-[11px] mb-10">
              Keşfet
            </h4>
            <ul className="space-y-5 text-sm text-zinc-500 font-medium">
              <li>
                <Link href="/market" className="hover:text-blue-500 transition-colors">
                  Abonelik Paketleri
                </Link>
              </li>
              <li>
                <Link href="/about" className="hover:text-blue-500 transition-colors">
                  Vizyonumuz
                </Link>
              </li>
              <li>
                <Link href="/login" className="hover:text-blue-500 transition-colors">
                  Öğrenci Girişi
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="text-white font-black uppercase tracking-[0.2em] text-[11px] mb-10">
              Güvenlik
            </h4>
            <ul className="space-y-5 text-sm text-zinc-500 font-medium">
              <li>
                <Link href="/privacy" className="hover:text-blue-500 transition-colors">
                  Gizlilik Sözleşmesi
                </Link>
              </li>
              <li>
                <Link href="/terms" className="hover:text-blue-500 transition-colors">
                  Kullanım Şartları
                </Link>
              </li>
              <li className="flex items-center gap-2 pt-4">
                <ShieldCheck size={16} className="text-emerald-500" />
                <span className="text-[10px] font-black uppercase tracking-widest text-zinc-600">
                  Secure Payments
                </span>
              </li>
            </ul>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-6 mt-24 pt-12 border-t border-zinc-900 flex flex-col md:flex-row items-center justify-between gap-8">
          <p className="text-zinc-600 text-xs font-medium tracking-wide">
            &copy; 2026 DataScienceTutor AI. Tüm hakları saklıdır.
          </p>
        </div>
      </footer>
    </div>
  );
}
