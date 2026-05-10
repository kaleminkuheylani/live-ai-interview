'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Script from 'next/script';
import {
  Play, CheckCircle2, Brain, Sparkles, Loader2, Terminal,
  BookOpen, BarChart2, Code2, ChevronLeft, Target, Zap,
  MessageSquare, X, AlertCircle, CheckCircle
} from 'lucide-react';

interface Step { id: string; type: string; goal: string; hint: string; }
interface Task { id: string; title: string; description: string; difficulty: string; dataset: string; steps: Step[]; }
interface StepState { code: string; output: string; feedback: any; }

declare global { interface Window { loadPyodide: any; } }

type TabId = 'code' | 'instructions' | 'variables';

export default function MobileWorkspace() {
  const { id } = useParams();
  const router = useRouter();

  const [task, setTask] = useState<Task | null>(null);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [stepData, setStepData] = useState<Record<number, StepState>>({});
  const [activeTab, setActiveTab] = useState<TabId>('instructions');
  const [isPyodideLoading, setIsPyodideLoading] = useState(true);
  const [pyodide, setPyodide] = useState<any>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [isValidating, setIsValidating] = useState(false);
  const [liveVariables, setLiveVariables] = useState<any[]>([]);
  const [previewData, setPreviewData] = useState<any>(null);
  const [showPreviewModal, setShowPreviewModal] = useState(false);
  const [userSession, setUserSession] = useState<any>(null);
  const [isCodeLoading, setIsCodeLoading] = useState(false);
  const [userEmail, setUserEmail] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000').replace(/\/$/, '');
  const isBusy = isPyodideLoading || isRunning || isValidating;
  const cellData = stepData[currentStepIndex] || { code: '', output: '', feedback: null };

  useEffect(() => {
    const token = localStorage.getItem('token');
    setUserEmail(localStorage.getItem('user_email') || '');
    if (!token && id !== 'basic-exploration') { router.push('/login'); return; }
    setIsPyodideLoading(false);
  }, [router, id]);

  useEffect(() => {
    async function fetchTask() {
      try {
        const res = await fetch(`${API_URL}/tutor/status?task_id=${id}`, {
          headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        if (!res.ok) return;
        const data = await res.json();
        if (data.session) setUserSession(data.session);
        if (data.current_task) setTask(data.current_task);
        if (id === data.session?.current_task_id) setCurrentStepIndex(data.session?.current_step_index || 0);
        if (data.cell_data) {
          const loaded: Record<number, StepState> = {};
          Object.entries(data.cell_data).forEach(([k, v]: [string, any]) => { loaded[parseInt(k)] = v; });
          setStepData(loaded);
        }
      } catch { setTask(null); }
    }
    fetchTask();
  }, [id, API_URL]);

  useEffect(() => {
    async function loadPyodideEnvironment() {
      setIsPyodideLoading(true);
      if (window.loadPyodide) {
        try {
          const pyodideInstance = await window.loadPyodide({
            indexURL: "https://cdn.jsdelivr.net/pyodide/v0.25.0/full/"
          });
          await pyodideInstance.loadPackage(['pandas', 'numpy', 'scikit-learn', 'pytest']);
          setPyodide(pyodideInstance);
        } catch (e) {
          console.error("Pyodide load error:", e);
        }
      }
      setIsPyodideLoading(false);
    }
    if (!pyodide) {
      loadPyodideEnvironment();
    }
  }, [task?.dataset, pyodide]);

  const syncVariables = () => {
    if (!pyodide) return;
    try {
      const varsStr = pyodide.runPython(`
import json
import pandas as pd
import numpy as np

def get_vars():
    result = []
    for k, v in globals().items():
        if k.startswith('_') or k in ['json', 'pd', 'np', 'get_vars']: continue
        v_type = type(v).__name__
        if v_type in ['DataFrame']:
            result.append({"name": k, "type": "DataFrame", "shape": f"{v.shape[0]}x{v.shape[1]}"})
        elif v_type in ['ndarray']:
            result.append({"name": k, "type": "ndarray", "shape": str(v.shape)})
        elif v_type in ['list', 'dict', 'int', 'float', 'str', 'bool']:
            result.append({"name": k, "type": v_type})
    return json.dumps(result)
get_vars()
      `);
      setLiveVariables(JSON.parse(varsStr));
    } catch (e) {
      console.error("Sync variables error:", e);
    }
  };

  const updateCode = (code: string) => {
    setStepData(p => ({ ...p, [currentStepIndex]: { ...(p[currentStepIndex] || { output: '', feedback: null }), code } }));
  };

  const handlePreview = async (varName: string) => {
    setPreviewData([{ "Bilgi": "Önizleme AWS Lambda üzerinden yakında desteklenecek." }]);
    setShowPreviewModal(true);
  };

  const handleRun = async (validate = false) => {
    if (isRunning) return;
    setIsRunning(true);
    if (validate) setIsValidating(true);
    const code = cellData.code;
    
    try {
      if (!pyodide) throw new Error("Pyodide is not loaded yet.");
      
      let output = "";
      pyodide.setStdout({ batched: (msg: string) => { output += msg + "\\n"; } });
      pyodide.setStderr({ batched: (msg: string) => { output += msg + "\\n"; } });
      
      if (task?.dataset) {
         pyodide.runPython(`
import pandas as pd
try:
    data = pd.read_csv('${task.dataset}')
except:
    pass
         `);
      }

      let execError = null;
      try {
        await pyodide.runPythonAsync(code);
      } catch (err: any) {
        execError = err;
        output += err.toString();
      }
      
      syncVariables();
      
      if (!output) output = "Success (No Output)";
      
      setStepData(p => ({ ...p, [currentStepIndex]: { ...(p[currentStepIndex] || { code, feedback: null }), output: output.trim() } }));

      if (validate && !execError) {
        const validateRes = await fetch(`${API_URL}/tutor/run-validate`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
          body: JSON.stringify({ session_id: task?.id, code, output, step_index: currentStepIndex, variables: liveVariables })
        });
        if (!validateRes.ok) throw new Error('Validation failed');
        const feedback = await validateRes.json();
        
        setStepData(p => ({ ...p, [currentStepIndex]: { ...p[currentStepIndex], feedback } }));
        if (feedback.session) setUserSession(feedback.session);
        if (feedback.validated) {
          if (currentStepIndex < (task?.steps.length || 0) - 1) {
            setTimeout(() => { setCurrentStepIndex(i => i + 1); setActiveTab('instructions'); }, 1200);
          } else {
            const confetti = (await import('canvas-confetti')).default;
            confetti({ particleCount: 150, spread: 70, origin: { y: 0.6 }, colors: ['#3b82f6', '#22c55e', '#ffffff'] });
          }
        }
      }
    } catch (err: any) {
      setStepData(p => ({ ...p, [currentStepIndex]: { ...p[currentStepIndex], output: `Error: ${err.message}` } }));
    } finally { setIsRunning(false); setIsValidating(false); }
  };

  const handleGetHint = async (type: 'draft' | 'sample') => {
    if (!task || isBusy) return;
    setIsCodeLoading(true);
    const step = task.steps[currentStepIndex];
    const prompt = type === 'draft'
      ? `Şu hedef için çözüm iskelet kodu üret (boşluklu): "${step.goal}". Sadece kod bloğu.`
      : `Şu hedef için tam çalışan Python kodu üret: "${step.goal}". Sadece kod bloğu.`;
    try {
      const res = await fetch(`${API_URL}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ content: prompt, session_id: task.id, context: { currentStep: step.goal, taskTitle: task.title, dataset: task.dataset } })
      });
      const data = await res.json();
      const match = data.response.match(/```(?:python)?\n([\s\S]*?)```/i);
      const code = match ? match[1] : data.response.replace(/```/g, '').trim();
      updateCode(code.trim());
      setActiveTab('code');
    } catch { /* silent */ }
    finally { setIsCodeLoading(false); }
  };

  if (!task) return (
    <div className="h-screen bg-[#0a0a0c] flex items-center justify-center">
      <div className="flex flex-col items-center gap-4">
        <Loader2 size={32} className="animate-spin text-blue-500" />
        <p className="text-zinc-500 text-xs font-black uppercase tracking-widest">Workspace Yükleniyor...</p>
      </div>
    </div>
  );

  const step = task.steps[currentStepIndex];
  const progress = Math.round(((currentStepIndex) / (task.steps.length || 1)) * 100);

  return (
    <div className="h-screen flex flex-col bg-[#0a0a0c] text-zinc-300 overflow-hidden select-none">
      <Script src="https://cdn.jsdelivr.net/pyodide/v0.25.0/full/pyodide.js" strategy="beforeInteractive" />
      {/* Top Nav */}
      <nav className="shrink-0 h-14 bg-[#0d1117] border-b border-zinc-800 flex items-center justify-between px-4 z-50">
        <div className="flex items-center gap-3">
          <button onClick={() => router.push('/workspace')} className="p-2 rounded-xl bg-zinc-900 border border-zinc-800 active:scale-95 transition-transform">
            <ChevronLeft size={16} className="text-zinc-400" />
          </button>
          <div className="flex-1 min-w-0">
            <p className="text-[10px] font-black uppercase tracking-widest text-blue-500">Workspace</p>
            <p className="text-xs font-bold text-white truncate max-w-[160px]">{task.title}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-green-500/10 border border-green-500/20 rounded-full">
            <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
            <span className="text-[9px] font-black text-green-500 uppercase">
              {isPyodideLoading ? "Pyodide Yükleniyor..." : "Pyodide Hazır"}
            </span>
          </div>
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-zinc-900 border border-zinc-800 rounded-full">
            <Zap size={10} className="text-yellow-400" />
            <span className="text-[9px] font-black text-white">{userSession?.experience_points || 0} XP</span>
          </div>
        </div>
      </nav>

      {/* Progress Bar */}
      <div className="shrink-0 h-1 bg-zinc-900">
        <div className="h-full bg-blue-600 transition-all duration-700" style={{ width: `${progress}%` }} />
      </div>

      {/* Step Pill */}
      <div className="shrink-0 px-4 py-2 bg-[#0d1117] border-b border-zinc-900 flex items-center justify-between">
        <div className="flex items-center gap-2">
          {task.steps.map((_, i) => (
            <div key={i} className={`h-2 rounded-full transition-all duration-500 ${i < currentStepIndex ? 'w-6 bg-green-500' :
                i === currentStepIndex ? 'w-8 bg-blue-500' :
                  'w-2 bg-zinc-800'
              }`} />
          ))}
        </div>
        <span className="text-[9px] font-black text-zinc-500 uppercase tracking-widest">
          {currentStepIndex + 1} / {task.steps.length}
        </span>
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-hidden relative">

        {/* INSTRUCTIONS TAB */}
        <div className={`absolute inset-0 overflow-y-auto p-4 space-y-4 transition-opacity duration-200 ${activeTab === 'instructions' ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'}`}>
          <div className="bg-zinc-900/60 border border-zinc-800 rounded-2xl p-4">
            <div className="flex items-center gap-2 mb-3">
              <div className="bg-blue-500/10 p-1.5 rounded-lg"><Target size={14} className="text-blue-400" /></div>
              <span className="text-[10px] font-black uppercase tracking-widest text-zinc-400">Aktif Hedef</span>
              <span className="ml-auto px-2 py-0.5 bg-zinc-800 rounded text-[9px] font-black text-zinc-400 uppercase">{step?.type}</span>
            </div>
            <h2 className="text-base font-bold text-white leading-snug mb-2">{step?.goal}</h2>
            <p className="text-xs text-zinc-500 leading-relaxed">
              Kodu &quot;Kod&quot; sekmesine yazıp önce <strong className="text-white">Çalıştır</strong>, ardından <strong className="text-white">Doğrula</strong> butonuna bas.
            </p>
          </div>

          {step?.hint && (
            <div className="bg-amber-500/5 border border-amber-500/20 rounded-2xl p-4">
              <div className="flex items-center gap-2 mb-2">
                <AlertCircle size={14} className="text-amber-400" />
                <span className="text-[10px] font-black uppercase tracking-widest text-amber-400">İpucu</span>
              </div>
              <p className="text-xs text-zinc-300 leading-relaxed">{step.hint}</p>
            </div>
          )}

          <div className="bg-zinc-900/40 border border-zinc-800 rounded-2xl p-4 space-y-2">
            <p className="text-[10px] font-black uppercase tracking-widest text-zinc-500 mb-3">AI Yardımı</p>
            <button
              onClick={() => handleGetHint('draft')}
              disabled={isBusy || isCodeLoading}
              className="w-full flex items-center justify-center gap-2 py-3 bg-blue-600/10 hover:bg-blue-600/20 active:bg-blue-600/30 border border-blue-500/20 rounded-xl text-[11px] font-bold text-blue-400 transition-all disabled:opacity-40"
            >
              {isCodeLoading ? <Loader2 size={14} className="animate-spin" /> : <Brain size={14} />}
              Çözüm Taslağı Getir
            </button>
            <button
              onClick={() => handleGetHint('sample')}
              disabled={isBusy || isCodeLoading}
              className="w-full flex items-center justify-center gap-2 py-3 bg-purple-600/10 hover:bg-purple-600/20 active:bg-purple-600/30 border border-purple-500/20 rounded-xl text-[11px] font-bold text-purple-400 transition-all disabled:opacity-40"
            >
              {isCodeLoading ? <Loader2 size={14} className="animate-spin" /> : <Sparkles size={14} />}
              Örnek Kod Getir
            </button>
          </div>

          {/* All steps overview */}
          <div className="bg-zinc-900/40 border border-zinc-800 rounded-2xl p-4 space-y-2">
            <p className="text-[10px] font-black uppercase tracking-widest text-zinc-500 mb-3">Tüm Adımlar</p>
            {task.steps.map((s, i) => (
              <div key={i} className={`flex items-center gap-3 p-3 rounded-xl border transition-all ${i < currentStepIndex ? 'border-green-500/20 bg-green-500/5' :
                  i === currentStepIndex ? 'border-blue-500/30 bg-blue-500/5' :
                    'border-zinc-800/50 opacity-50'
                }`}>
                <div className={`w-6 h-6 rounded-lg flex items-center justify-center text-[10px] font-black shrink-0 ${i < currentStepIndex ? 'bg-green-500 text-white' :
                    i === currentStepIndex ? 'bg-blue-600 text-white' :
                      'bg-zinc-800 text-zinc-500'
                  }`}>
                  {i < currentStepIndex ? <CheckCircle size={12} /> : i + 1}
                </div>
                <p className="text-xs text-zinc-300 leading-tight">{s.goal}</p>
              </div>
            ))}
          </div>
        </div>

        {/* CODE TAB */}
        <div className={`absolute inset-0 flex flex-col transition-opacity duration-200 ${activeTab === 'code' ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'}`}>
          {/* Code editor */}
          <div className="flex-1 relative overflow-hidden">
            <div className="absolute top-0 left-0 right-0 h-8 bg-[#1e1e1e] border-b border-zinc-800 flex items-center px-4 gap-2 z-10">
              <div className="w-2 h-2 rounded-full bg-red-500/60" />
              <div className="w-2 h-2 rounded-full bg-yellow-500/60" />
              <div className="w-2 h-2 rounded-full bg-green-500/60" />
              <span className="ml-2 text-[9px] text-zinc-600 font-mono uppercase tracking-widest">step_{currentStepIndex + 1}.py</span>
            </div>
            <textarea
              ref={textareaRef}
              value={cellData.code}
              onChange={e => updateCode(e.target.value)}
              placeholder={`# Adım ${currentStepIndex + 1}: ${step?.goal}\nimport pandas as pd\nimport numpy as np\n\n`}
              spellCheck={false}
              autoCapitalize="none"
              autoCorrect="off"
              className="absolute inset-0 pt-10 px-4 pb-4 w-full h-full bg-[#1e1e1e] text-zinc-200 font-mono text-sm resize-none outline-none leading-relaxed mobile-code-editor"
              style={{ fontFamily: "'JetBrains Mono', 'Fira Code', 'Courier New', monospace" }}
            />
          </div>

          {/* Output */}
          {cellData.output && (
            <div className="shrink-0 max-h-40 border-t border-zinc-800 bg-[#010409] flex flex-col">
              <div className="px-4 py-2 flex items-center gap-2 border-b border-zinc-900">
                <Terminal size={10} className="text-zinc-500" />
                <span className="text-[9px] font-black uppercase tracking-widest text-zinc-500">Output</span>
                <button onClick={() => setStepData(p => ({ ...p, [currentStepIndex]: { ...p[currentStepIndex], output: '' } }))}
                  className="ml-auto text-zinc-700 hover:text-zinc-400">
                  <X size={12} />
                </button>
              </div>
              <div className="p-4 font-mono text-xs text-zinc-400 overflow-y-auto whitespace-pre-wrap flex-1">
                {cellData.output}
              </div>
            </div>
          )}

          {/* Feedback */}
          {cellData.feedback && (
            <div className={`shrink-0 px-4 py-3 border-t flex items-start gap-3 ${cellData.feedback.validated ? 'bg-green-500/5 border-green-500/20' : 'bg-blue-500/5 border-blue-500/20'}`}>
              <div className={`mt-0.5 shrink-0 ${cellData.feedback.validated ? 'text-green-500' : 'text-blue-400'}`}>
                {cellData.feedback.validated ? <CheckCircle2 size={14} /> : <MessageSquare size={14} />}
              </div>
              <p className="text-xs text-zinc-300 leading-relaxed italic">
                {(cellData.feedback.feedback || cellData.feedback.message || '').replace('ONAYLANDI', '').replace('VALIDATED', '').trim()}
              </p>
            </div>
          )}

          {/* Action buttons */}
          <div className="shrink-0 px-4 py-3 bg-[#0d1117] border-t border-zinc-800 flex gap-2">
            <button
              onClick={() => handleRun(false)}
              disabled={isBusy}
              className="flex-1 flex items-center justify-center gap-2 py-3.5 bg-zinc-800 hover:bg-zinc-700 active:bg-zinc-900 text-white rounded-xl text-xs font-bold uppercase tracking-wider transition-all disabled:opacity-40"
            >
              {isRunning && !isValidating ? <Loader2 size={14} className="animate-spin" /> : <Play size={14} className="text-green-400 fill-green-400" />}
              Çalıştır
            </button>
            <button
              onClick={() => handleRun(true)}
              disabled={isBusy}
              className="flex-1 flex items-center justify-center gap-2 py-3.5 bg-blue-600 hover:bg-blue-500 active:bg-blue-700 text-white rounded-xl text-xs font-bold uppercase tracking-wider transition-all shadow-lg shadow-blue-900/30 disabled:opacity-40"
            >
              {isValidating ? <Loader2 size={14} className="animate-spin" /> : <CheckCircle2 size={14} />}
              Doğrula
            </button>
          </div>
        </div>

        {/* VARIABLES TAB */}
        <div className={`absolute inset-0 overflow-y-auto p-4 space-y-3 transition-opacity duration-200 ${activeTab === 'variables' ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'}`}>
          <div className="flex items-center justify-between mb-2">
            <p className="text-[10px] font-black uppercase tracking-widest text-zinc-500">Bellekteki Değişkenler</p>
            <span className="text-[9px] text-zinc-600 font-mono">{liveVariables.length} object</span>
          </div>
          {liveVariables.length === 0 ? (
            <div className="py-16 flex flex-col items-center gap-3 opacity-40">
              <BarChart2 size={32} className="text-zinc-700" />
              <p className="text-xs text-zinc-600 font-bold uppercase tracking-wider text-center">Henüz değişken yok.<br />Kodu çalıştırınca burada görünür.</p>
            </div>
          ) : (
            liveVariables.map(v => (
              <div key={v.name} className="p-4 bg-zinc-900/50 border border-zinc-800 rounded-2xl flex items-center justify-between">
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-bold text-white font-mono truncate">{v.name}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="px-1.5 py-0.5 bg-green-500/10 text-green-400 text-[8px] font-black uppercase rounded border border-green-500/20">
                      {v.type}
                    </span>
                    {v.shape && <span className="text-[9px] text-zinc-500 font-mono">{v.shape}</span>}
                  </div>
                </div>
                {(v.type === 'DataFrame' || v.type === 'ndarray') && (
                  <button
                    onClick={() => handlePreview(v.name)}
                    className="p-3 bg-blue-600/10 text-blue-400 rounded-xl border border-blue-500/20 active:scale-90 transition-all"
                  >
                    <Terminal size={14} />
                  </button>
                )}
              </div>
            ))
          )}

          {/* PREVIEW MODAL */}
          {showPreviewModal && previewData && (
            <div className="fixed inset-0 z-[100] bg-black/95 backdrop-blur-xl flex flex-col animate-in fade-in slide-in-from-bottom-4 duration-300">
              <div className="h-14 border-b border-zinc-800 flex items-center justify-between px-6 shrink-0">
                <div className="flex items-center gap-3">
                  <BarChart2 size={16} className="text-blue-500" />
                  <span className="text-xs font-black uppercase tracking-widest text-white">Veri Önizleme</span>
                </div>
                <button onClick={() => setShowPreviewModal(false)} className="p-2 text-zinc-500 hover:text-white">
                  <X size={20} />
                </button>
              </div>
              <div className="flex-1 overflow-auto p-4">
                <div className="rounded-xl border border-zinc-800 bg-[#0d1117] overflow-hidden">
                  <table className="w-full text-left border-collapse min-w-[600px]">
                    <thead>
                      <tr className="bg-zinc-900">
                        {Object.keys(previewData[0] || {}).map(k => (
                          <th key={k} className="px-4 py-3 text-[9px] font-black uppercase tracking-widest text-zinc-500 border-b border-zinc-800">{k}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {previewData.map((row: any, i: number) => (
                        <tr key={i} className="border-b border-zinc-900/50">
                          {Object.values(row).map((val: any, j: number) => (
                            <td key={j} className="px-4 py-3 text-[10px] font-mono text-zinc-300 whitespace-nowrap">{String(val)}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
              <div className="p-4 bg-zinc-950 border-t border-zinc-900 text-center">
                <p className="text-[9px] text-zinc-600 font-bold uppercase tracking-widest">İlk 5 satır gösteriliyor</p>
              </div>
            </div>
          )}
          {task.dataset && (
            <div className="p-4 bg-blue-600/5 border border-blue-500/20 rounded-2xl flex items-center gap-3">
              <div className="bg-blue-500/10 p-2 rounded-lg"><Code2 size={14} className="text-blue-400" /></div>
              <div className="flex-1 min-w-0">
                <p className="text-xs font-bold text-white truncate">{task.dataset}</p>
                <p className="text-[9px] text-zinc-500 font-mono">Virtual Disk · Mounted</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Tab Bar */}
      <nav className="shrink-0 h-16 bg-[#0d1117] border-t border-zinc-800 flex items-center safe-area-pb z-50">
        {([
          { id: 'instructions' as TabId, label: 'Talimatlar', icon: <BookOpen size={20} /> },
          { id: 'code' as TabId, label: 'Kod', icon: <Code2 size={20} /> },
          { id: 'variables' as TabId, label: 'Veriler', icon: <BarChart2 size={20} /> },
        ] as { id: TabId; label: string; icon: React.ReactNode }[]).map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 flex flex-col items-center justify-center gap-1 h-full transition-all active:scale-95 ${activeTab === tab.id
                ? 'text-blue-400'
                : 'text-zinc-600'
              }`}
          >
            {tab.icon}
            <span className="text-[9px] font-black uppercase tracking-wider">{tab.label}</span>
            {activeTab === tab.id && <div className="absolute bottom-0 w-8 h-0.5 bg-blue-500 rounded-full" style={{ marginBottom: '0px' }} />}
          </button>
        ))}
      </nav>
    </div>
  );
}
