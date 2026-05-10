"use client";

import React, { useState, useEffect } from "react";
import { Hash, Type, Table, Activity, Database, FileSpreadsheet, Download, Eye, X, Loader2 } from "lucide-react";

interface Variable {
  name: string;
  type: string;
  shape: string;
  status: string;
}

interface VariableInspectorProps {
  liveData?: Variable[];
  pinnedDataset?: string;
  onPreview: (varName: string, isFile?: boolean) => void;
  previewData?: any;
}

const VariableInspector: React.FC<VariableInspectorProps> = ({ liveData = [], pinnedDataset, onPreview, previewData }) => {
  const [pulse, setPulse] = useState(false);
  const [showPreviewModal, setShowPreviewModal] = useState(false);
  const [isPreviewLoading, setIsPreviewLoading] = useState(false);
  
  useEffect(() => {
    const interval = setInterval(() => {
      setPulse(true);
      setTimeout(() => setPulse(false), 2000);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (previewData) {
        setShowPreviewModal(true);
        setIsPreviewLoading(false);
    }
  }, [previewData]);

  const handlePreviewClick = (name: string, isFile: boolean = false) => {
    setIsPreviewLoading(true);
    onPreview(name, isFile);
  };

  return (
    <div className="flex flex-col flex-1 min-h-0 bg-zinc-950 border border-zinc-800 rounded-3xl overflow-hidden relative">
      <div className="p-5 border-b border-zinc-800 bg-gradient-to-br from-zinc-900/80 to-zinc-950 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="bg-green-500/10 p-2 rounded-xl">
            <Activity size={18} className={`text-green-500 ${pulse ? 'animate-pulse' : ''}`} />
          </div>
          <div>
            <h2 className="text-xs font-black uppercase tracking-[0.15em] text-white">Data & Variables</h2>
            <div className="flex items-center gap-1.5 mt-0.5">
               <span className="w-1 h-1 rounded-full bg-green-500 animate-ping" />
               <span className="text-[9px] text-zinc-500 font-bold uppercase tracking-widest">Live Session</span>
            </div>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-6 scrollbar-thin">
        
        {/* Pinned Datasets Section */}
        {pinnedDataset && (
          <section className="space-y-3">
            <div className="flex items-center gap-2 px-1">
              <FileSpreadsheet size={12} className="text-zinc-600" />
              <span className="text-[10px] font-black uppercase tracking-widest text-zinc-500">Target Dataset</span>
            </div>
            <div className="bg-blue-600/5 border border-blue-500/20 rounded-2xl p-4 flex items-center justify-between group hover:bg-blue-600/10 transition-all">
              <div className="flex items-center gap-3">
                <div className="bg-blue-500/20 p-2 rounded-lg">
                  <FileSpreadsheet size={16} className="text-blue-400" />
                </div>
                <div>
                  <div className="text-[13px] font-bold text-white mb-0.5">{pinnedDataset}</div>
                  <div className="text-[10px] text-zinc-500 font-mono italic">Virtual Disk File</div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button 
                    onClick={() => handlePreviewClick(pinnedDataset, true)}
                    disabled={isPreviewLoading}
                    className="p-2 bg-zinc-900 hover:bg-zinc-800 text-zinc-400 hover:text-blue-500 rounded-lg border border-zinc-800 transition-all"
                    title="Dosya içeriğini önizle (İlk 4 Satır)"
                >
                    {isPreviewLoading ? <Loader2 size={14} className="animate-spin" /> : <Eye size={14} />}
                </button>
                <button className="p-2 text-zinc-700 hover:text-zinc-500">
                    <Download size={14} />
                </button>
              </div>
            </div>
          </section>
        )}

        {/* Live Variables Section */}
        <section className="space-y-3">
          <div className="flex items-center gap-2 px-1">
            <Hash size={12} className="text-zinc-600" />
            <span className="text-[10px] font-black uppercase tracking-widest text-zinc-500">In-Memory Objects</span>
          </div>
          
          <div className="space-y-2">
            {liveData.length === 0 ? (
              <div className="py-8 flex flex-col items-center justify-center text-center opacity-50">
                 <Database size={32} className="text-zinc-800 mb-3" />
                 <p className="text-[10px] text-zinc-600 font-bold uppercase tracking-wider leading-relaxed">
                   Memory is empty.<br/>Load data to inspect.
                 </p>
              </div>
            ) : (
              liveData.map((v) => (
                <div
                  key={v.name}
                  className="group flex flex-col p-4 rounded-2xl bg-zinc-900/30 hover:bg-zinc-900/80 transition-all border border-zinc-800/50 hover:border-blue-500/30 relative overflow-hidden"
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-bold text-zinc-200 group-hover:text-white transition-colors font-mono">
                        {v.name}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      {(v.type === 'DataFrame' || v.type === 'ndarray') && (
                        <button 
                          onClick={() => handlePreviewClick(v.name)}
                          className="p-1 text-zinc-600 hover:text-blue-500 transition-colors"
                          title="Önizle (İlk 4 Satır)"
                        >
                          <Eye size={12} />
                        </button>
                      )}
                      <div className="text-[8px] font-black uppercase tracking-tighter px-1.5 py-0.5 rounded-md bg-green-500/10 text-green-500">
                        {v.type}
                      </div>
                    </div>
                  </div>
                  
                  {v.shape && (
                    <div className="flex items-center gap-1.5 opacity-60">
                      <Table size={12} className="text-zinc-500" />
                      <span className="text-[11px] font-mono text-zinc-400">{v.shape}</span>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </section>
      </div>

      {/* DATA PREVIEW OVERLAY */}
      {showPreviewModal && previewData && (
        <div className="absolute inset-0 z-50 bg-black/95 backdrop-blur-xl p-6 flex flex-col animate-in fade-in zoom-in-95 duration-300">
           <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                 <Table size={18} className="text-blue-500" />
                 <div>
                    <h3 className="text-sm font-bold text-white uppercase tracking-wider">Data Preview</h3>
                    <p className="text-[9px] text-zinc-500 font-bold uppercase tracking-widest mt-0.5">Showing first 4 rows</p>
                 </div>
              </div>
              <button onClick={() => setShowPreviewModal(false)} className="p-2 text-zinc-500 hover:text-white transition-colors bg-zinc-900 rounded-full">
                <X size={18} />
              </button>
           </div>
           
           <div className="flex-1 overflow-auto rounded-2xl border border-zinc-800 bg-zinc-950/50 scrollbar-thin shadow-inner">
              <table className="w-full text-left border-collapse min-w-[500px]">
                 <thead>
                    <tr className="bg-zinc-900/80 sticky top-0 z-10">
                       {Object.keys(previewData[0] || {}).map(key => (
                         <th key={key} className="px-4 py-4 text-[10px] font-black uppercase tracking-widest text-zinc-400 border-b border-zinc-800 whitespace-nowrap">
                            {key}
                         </th>
                       ))}
                    </tr>
                 </thead>
                 <tbody>
                    {previewData.map((row: any, i: number) => (
                      <tr key={i} className="border-b border-zinc-900/50 hover:bg-white/5 transition-colors">
                         {Object.values(row).map((val: any, j: number) => (
                           <td key={j} className="px-4 py-4 text-xs font-mono text-zinc-300 whitespace-nowrap truncate max-w-[200px]">
                              {String(val)}
                           </td>
                         ))}
                      </tr>
                    ))}
                 </tbody>
              </table>
           </div>
           <div className="mt-4 flex items-center justify-between">
                <span className="text-[9px] text-zinc-600 font-bold uppercase tracking-[0.2em]">Live Kernel Sync</span>
                <span className="text-[9px] text-zinc-400 font-mono">Row count limited to 4</span>
           </div>
        </div>
      )}
      
      <div className="p-4 bg-zinc-950 border-t border-zinc-900 flex items-center justify-between shrink-0">
         <span className="text-[10px] text-zinc-600 font-bold uppercase tracking-widest">Active State</span>
         <span className="text-[10px] text-zinc-400 font-mono italic">{liveData.length} Variables</span>
      </div>
    </div>
  );
};

export default VariableInspector;
