import React from 'react';
import Header from '@/components/Header';
import { Brain, Heart, Users, Mail, Target, Zap } from 'lucide-react';
import { Metadata } from 'next';

export const metadata: Metadata = {
  title: "Vizyonumuz ve Misyonumuz | DataScienceTutor",
  description: "DataScienceTutor'un vizyonu ve Türkiye'deki veri bilimi ekosistemini yapay zeka desteğiyle güçlendirme misyonu hakkında bilgi edinin. AI mentorluk felsefemizi keşfedin.",
  keywords: [
    "veri bilimi eğitimi vizyon",
    "ai powered learning mission",
    "datasciencetutor hakkında",
    "yapay zeka destekli eğitim teknolojileri",
    "python öğrenme platformu vizyonu"
  ],
};

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-black text-white font-sans">
      <Header />
      
      <main className="max-w-4xl mx-auto px-6 py-20">
        <div className="text-center mb-16">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-black uppercase tracking-widest mb-6">
            <Target className="w-3 h-3" />
            Vizyonumuz
          </div>
          <h1 className="text-5xl font-black mb-6 tracking-tight">
            Türkiye'nin Veri Bilimi <br />
            <span className="text-blue-500 italic">Geleceğini İnşa Ediyoruz.</span>
          </h1>
          <p className="text-zinc-400 text-xl leading-relaxed max-w-2xl mx-auto">
            Küçük bir bütçe ve büyük bir inançla yola çıktık. Amacımız, Türkiye'deki Python ve Veri Bilimi ekosistemini yapay zeka desteğiyle güçlendirmek.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-20">
          <div className="p-8 rounded-3xl bg-zinc-900/50 border border-zinc-800 hover:border-blue-500/30 transition-all group">
            <div className="w-12 h-12 rounded-2xl bg-blue-500/20 flex items-center justify-center text-blue-400 mb-6 group-hover:scale-110 transition-transform">
              <Zap className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-bold mb-3">Sadece Doğrulama Kredisi</h3>
            <p className="text-zinc-400 leading-relaxed">
              Platformumuzda ödediğiniz her kuruş sadece AI'ın kodunuzu doğrulaması ve size mentorluk yapması için harcanır. Eğitim içeriğine erişim her zaman özgür kalacaktır.
            </p>
          </div>

          <div className="p-8 rounded-3xl bg-zinc-900/50 border border-zinc-800 hover:border-blue-500/30 transition-all group">
            <div className="w-12 h-12 rounded-2xl bg-blue-500/20 flex items-center justify-center text-blue-400 mb-6 group-hover:scale-110 transition-transform">
              <Brain className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-bold mb-3">Yapay Zeka Destekli İçerik</h3>
            <p className="text-zinc-400 leading-relaxed">
              Müfredatımız ve mentorluk sistemimiz, en güncel yapay zeka modelleri tarafından, gerçek dünya senaryoları gözetilerek üretilmiştir.
            </p>
          </div>
        </div>

        <div className="p-10 rounded-[2.5rem] bg-gradient-to-br from-blue-600 to-blue-900 relative overflow-hidden shadow-2xl">
          <div className="relative z-10">
            <h2 className="text-3xl font-black mb-6">Biz Kimiz?</h2>
            <p className="text-blue-100 text-lg leading-relaxed mb-8">
              Ben <span className="font-bold text-white">&lt;curious_developer&gt;</span>. Bu proje, büyük şirketlerin devasa bütçeleriyle değil, projeye inanan küçük bir ekibin tutkusuyla geliştirildi. 
              Kısıtlı imkanlarla, Türkiye'deki yazılımcı adaylarına dünya standartlarında bir deneyim sunmak için çalışıyoruz.
            </p>
            
            <div className="flex flex-wrap gap-6 items-center">
              <a 
                href="mailto:mkemal@datasciencetutor.cloud" 
                className="flex items-center gap-3 px-6 py-3 bg-white text-blue-900 rounded-2xl font-black text-sm uppercase tracking-widest hover:bg-blue-50 transition-all"
              >
                <Mail className="w-4 h-4" />
                Destek & İletişim
              </a>
              <p className="text-blue-200 text-sm font-medium">
                Sorularınız ve önerileriniz için: <span className="text-white border-b border-white/30">mkemal@datasciencetutor.cloud</span>
              </p>
            </div>
          </div>
          
          <div className="absolute top-[-20%] right-[-10%] w-96 h-96 bg-white/10 rounded-full blur-[100px]"></div>
        </div>

        <footer className="mt-20 text-center text-zinc-600 text-sm">
          &copy; 2026 DataScienceTutor. Küçük bir ekip, büyük bir vizyon.
        </footer>
      </main>
    </div>
  );
}
