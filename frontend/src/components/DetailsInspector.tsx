"use client";

import React from "react";
import { Sparkles, CheckCircle, Target, Info, ArrowRight, Zap } from "lucide-react";

interface Step {
  type: string;
  goal: string;
}

interface DetailsInspectorProps {
  step: Step | null;
  stepIndex: number;
  totalSteps?: number;
}

const DetailsInspector: React.FC<DetailsInspectorProps> = ({ step, stepIndex, totalSteps = 4 }) => {
  if (!step) {
    return (
      <div className="flex flex-col h-full bg-zinc-950 border border-zinc-800 rounded-3xl items-center justify-center text-zinc-600 italic text-xs">
        Objective loading...
      </div>
    );
  }

  return (
    <div className="flex flex-col flex-1 min-h-0 bg-zinc-950 border border-zinc-800 rounded-3xl overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
      <div className="p-5 border-b border-zinc-800 bg-gradient-to-br from-zinc-900/80 to-zinc-950 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="bg-zinc-800 p-2 rounded-xl">
            <Target size={18} className="text-zinc-400" />
          </div>
          <div>
            <h2 className="text-xs font-black uppercase tracking-[0.1em] text-white">Giriş & Talimatlar</h2>
            <div className="flex items-center gap-1.5 mt-0.5">
               <span className="text-[9px] text-zinc-500 font-bold uppercase tracking-widest">Çalışma Alanı</span>
            </div>
          </div>
        </div>
        <div className="bg-zinc-900 px-2.5 py-1 rounded-lg border border-zinc-800 flex items-center gap-2">
           <Zap size={10} className="text-blue-500 fill-blue-500" />
           <span className="text-[10px] font-bold text-white">{Math.round(((stepIndex + 1) / (totalSteps || 1)) * 100)}%</span>
        </div>
      </div>
 
      <div className="flex-1 overflow-y-auto p-5 space-y-8 scrollbar-thin">
        {/* Current Objective */}
        <section className="space-y-4">
          <div className="flex items-center gap-2 text-zinc-500">
             <Info size={14} className="text-zinc-500" />
             <span className="text-[10px] font-black uppercase tracking-[0.2em]">Aktif Hedef</span>
          </div>
          <div className="relative p-5 bg-zinc-900/50 border border-zinc-800 rounded-2xl overflow-hidden group">
            <h3 className="text-[11px] font-bold text-zinc-500 mb-1 uppercase tracking-tighter">Adım {stepIndex + 1}: {step.type.toUpperCase()}</h3>
            <h3 className="text-sm font-bold text-white mb-2 leading-tight">{step.goal}</h3>
            <p className="text-xs text-zinc-500 leading-relaxed italic">
              Bu adımı tamamlamak için kodunuzu ilgili hücreye yazın ve "Doğrula" butonuna basın.
            </p>
          </div>
        </section>
 
        {/* Requirements Checklist */}
        <section className="space-y-4">
          <div className="flex items-center gap-2 text-zinc-500">
             <CheckCircle size={14} className="text-green-500" />
             <span className="text-[10px] font-black uppercase tracking-[0.2em]">Tamamlama Kriterleri</span>
          </div>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-zinc-900/40 rounded-xl border border-zinc-800/50">
              <span className="text-[11px] font-medium text-zinc-300">
                 Kodun başarıyla çalıştırılması
              </span>
              <div className="w-3.5 h-3.5 rounded-full border-2 border-zinc-800" />
            </div>
            <div className="flex items-center justify-between p-3 bg-zinc-900/40 rounded-xl border border-zinc-800/50">
              <span className="text-[11px] font-medium text-zinc-300">
                 Hedefteki veri yapısının oluşturulması
              </span>
              <div className="w-3.5 h-3.5 rounded-full border-2 border-zinc-800" />
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};

export default DetailsInspector;
