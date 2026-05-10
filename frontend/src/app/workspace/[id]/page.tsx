'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useParams, useRouter } from 'next/navigation';
import {
  Play,
  CheckCircle,
  Terminal,
  Loader2,
  AlertCircle,
  Zap,
  CheckCircle2,
  Brain,
  Target,
  Activity,
  Layout,
  Code,
  MessageSquare,
  Sparkles,
  Smartphone,
  ShieldCheck
} from 'lucide-react';
import Editor from '@monaco-editor/react';
import Script from 'next/script';

// Components
import DetailsInspector from '@/components/DetailsInspector';
import VariableInspector from '@/components/VariableInspector';


interface Step {
  id: string;
  type: string;
  goal: string;
  hint: string;
}

interface Task {
  id: string;
  title: string;
  description: string;
  difficulty: string;
  dataset: string;
  steps: Step[];
}

interface StepState {
  code: string;
  output: string;
  feedback: any;
}

declare global {
  interface Window {
    loadPyodide: any;
  }
}

export default function WorkspaceDetailPage() {
  const { id } = useParams();
  const router = useRouter();

  const [task, setTask] = useState<Task | null>(null);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [stepData, setStepData] = useState<Record<number, StepState>>({});
  const [activeTab, setActiveTab] = useState<'details' | 'variables'>('details');
  const [isPyodideLoading, setIsPyodideLoading] = useState(true);
  const [pyodide, setPyodide] = useState<any>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [isValidating, setIsValidating] = useState(false);
  const [liveVariables, setLiveVariables] = useState<any[]>([]);
  const [previewData, setPreviewData] = useState<any>(null);
  const [isAIChatOpen, setIsAIChatOpen] = useState(false);
  const [userSession, setUserSession] = useState<any>(null);
  const [isCodeLoading, setIsCodeLoading] = useState<Record<number, boolean>>({});
  const [userEmail, setUserEmail] = useState('');

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000').replace(/\/$/, '');
  const isBusy = isRunning || isValidating;

  useEffect(() => {
    const token = localStorage.getItem('token');
    setUserEmail(localStorage.getItem('user_email') || '');
    if (!token && id !== 'basic-exploration') {
      router.push('/login');
      return;
    }

    // Auto-redirect to mobile version if screen is small
    if (typeof window !== 'undefined' && window.innerWidth < 768) {
      router.replace(`/mobile/${id}`);
      return;
    }
  }, [router, id]);

  useEffect(() => {
    async function fetchTask() {
      try {
        console.log("Fetching session status and task for ID:", id);
        const res = await fetch(`${API_URL}/tutor/status?task_id=${id}`, {
          headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        if (!res.ok) {
          const text = await res.text();
          console.error("Backend error (status):", res.status, text);
          throw new Error(`Backend returned ${res.status}`);
        }
        const statusData = await res.json();
        console.log("Session status received:", statusData);
        
        if (statusData.session) setUserSession(statusData.session);
        if (statusData.current_task) setTask(statusData.current_task);
        
        // Always set the current step index based on the session's progress for THIS task
        // If it's the user's active task, use the session's step index.
        // Otherwise, default to 0 (or we could store per-task step index in future).
        if (id === statusData.session?.current_task_id) {
          setCurrentStepIndex(statusData.session?.current_step_index || 0);
        } else {
          setCurrentStepIndex(0);
        }

        // Load cell_data if available
        if (statusData.cell_data) {
          const loadedStepData: Record<number, StepState> = {};
          Object.entries(statusData.cell_data).forEach(([key, val]: [string, any]) => {
            loadedStepData[parseInt(key)] = val;
          });
          setStepData(loadedStepData);
        } else {
          setStepData({}); // Clear stale data if no state exists for this task
        }
      } catch (err) {
        console.error("Fetch Error:", err);
        setTask(null);
      }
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
    // Dataset loading is now handled locally if dataset exists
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

  const handleRunCell = async (index: number, code: string, validate = false) => {
    if (isRunning) return;
    setIsRunning(true);
    if (validate) setIsValidating(true);

    try {
      if (!pyodide) throw new Error("Pyodide is not loaded yet.");
      
      let output = "";
      pyodide.setStdout({ batched: (msg: string) => { output += msg + "\\n"; } });
      pyodide.setStderr({ batched: (msg: string) => { output += msg + "\\n"; } });
      
      // Load dataset if needed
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
      
      setStepData(prev => ({
        ...prev,
        [index]: { ...(prev[index] || { code, feedback: null }), output: output.trim() }
      }));

      if (validate && !execError) {
        await runValidation(index, code, output);
      }
    } catch (err: any) {
      setStepData(prev => ({
        ...prev,
        [index]: { ...(prev[index] || { code, feedback: null }), output: `Error: ${err.message}` }
      }));
    } finally {
      setIsRunning(false);
      setIsValidating(false);
    }
  };

  const runValidation = async (index: number, code: string, output: string) => {
    try {
      const res = await fetch(`${API_URL}/tutor/run-validate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ session_id: task?.id, code, output, step_index: index, variables: liveVariables })
      });
      const feedback = await res.json();
      setStepData(prev => ({ ...prev, [index]: { ...prev[index], feedback } }));
      if (feedback.session) setUserSession(feedback.session);
      
      if (feedback.validated) {
        if (index === currentStepIndex && index < (task?.steps.length || 0) - 1) {
          setCurrentStepIndex(index + 1);
        } else if (index === (task?.steps.length || 0) - 1) {
          const confetti = (await import('canvas-confetti')).default;
          confetti({ particleCount: 150, spread: 70, origin: { y: 0.6 } });
        }
      }
    } catch (err) { console.error("Validation error:", err); }
  };

  const handleGetSampleCode = async (index: number) => {
    if (!task || isBusy) return;
    setIsCodeLoading(prev => ({ ...prev, [index]: true }));
    const step = task.steps[index];
    try {
      const res = await fetch(`${API_URL}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({
          content: `Sen bir veri bilimi uzmanısın. Şu hedef için TAM ve ÇALIŞAN bir Python kod örneği üret: "${step.goal}". Sadece kod bloğunu ver.`,
          session_id: task.id,
          context: {
            currentStep: step.goal,
            taskTitle: task.title,
            liveVariables: liveVariables,
            dataset: task.dataset
          }
        })
      });
      const data = await res.json();
      const codeRegex = /```(?:python)?\n([\s\S]*?)```/i;
      const match = data.response.match(codeRegex);
      const code = match ? match[1] : data.response.replace(/```/g, '').trim();
      setStepData(prev => ({ ...prev, [index]: { ...(prev[index] || { output: "" }), code: code.trim() } }));
    } catch (err) { console.error("Sample Code Error:", err); }
    finally { setIsCodeLoading(prev => ({ ...prev, [index]: false })); }
  };

  const handleGetSolutionDraft = async (index: number) => {
    if (!task || isBusy) return;
    setIsCodeLoading(prev => ({ ...prev, [index]: true }));
    const step = task.steps[index];
    try {
      const res = await fetch(`${API_URL}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({
          content: `Sen bir veri bilimi mentorusun. Şu hedef için bir 'Çözüm Taslağı' (boşlukları olan veya yorum satırlı iskelet kod) üret: "${step.goal}". Öğrencinin kendisinin tamamlaması için bir yapı sun. Sadece kod bloğunu ver.`,
          session_id: task.id,
          context: {
            currentStep: step.goal,
            taskTitle: task.title,
            liveVariables: liveVariables,
            dataset: task.dataset
          }
        })
      });
      const data = await res.json();
      const codeRegex = /```(?:python)?\n([\s\S]*?)```/i;
      const match = data.response.match(codeRegex);
      const code = match ? match[1] : data.response.replace(/```/g, '').trim();
      setStepData(prev => ({ ...prev, [index]: { ...(prev[index] || { output: "" }), code: code.trim() } }));
    } catch (err) { console.error("Solution Draft Error:", err); }
    finally {
      setIsCodeLoading(prev => ({ ...prev, [index]: false }));
    }
  };

  const handlePreview = async (varName: string, isFile = false) => {
    setPreviewData([{ "Bilgi": "Önizleme AWS Lambda üzerinden yakında desteklenecek." }]);
  };

  if (!task) return <div className="h-screen bg-black flex items-center justify-center text-white text-xs animate-pulse font-black uppercase tracking-widest">Initialising Workspace...</div>;

  return (
    <div className="h-screen flex flex-col bg-[#0a0a0c] text-zinc-300 font-sans selection:bg-blue-500/30 overflow-hidden">
      <Script src="https://cdn.jsdelivr.net/pyodide/v0.25.0/full/pyodide.js" strategy="beforeInteractive" />
      <nav className="h-12 border-b border-zinc-800 bg-[#0d1117] flex items-center justify-between px-6 shrink-0 z-50">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 cursor-pointer" onClick={() => router.push('/workspace')}>
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center shadow-lg shadow-blue-500/20">
              <ShieldCheck className="text-white w-5 h-5" />
            </div>
            <span className="text-lg font-bold tracking-tight text-white">DataScience<span className="text-blue-500">Tutor</span></span>
          </div>
          <div className="h-4 w-px bg-zinc-800 mx-2" />
          <div className="flex items-center gap-2 text-[10px] font-bold text-zinc-500"><Code size={12} /><span>{task.title}</span></div>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-4 px-4 py-1.5 bg-zinc-900/50 border border-zinc-800 rounded-2xl mr-2">
            <div className="flex items-center gap-2">
              <div className="bg-yellow-500/20 p-1 rounded-md"><Target size={10} className="text-yellow-500" /></div>
              <span className="text-[10px] font-black text-white">{userSession?.experience_points || 0} <span className="text-zinc-500">XP</span></span>
            </div>
            <div className="w-px h-3 bg-zinc-800" />
            <div className="flex items-center gap-2">
              <div className="bg-green-500/20 p-1 rounded-md"><Zap size={10} className="text-green-500" /></div>
              <span className="text-[10px] font-black text-white">
                {userSession?.is_subscribed ? "∞" : userSession?.credits || 0} 
                <span className="text-zinc-500 ml-1 uppercase">Kredi</span>
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 bg-green-500/10 border border-green-500/20 rounded-full">
            <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
            <span className="text-[9px] font-black uppercase tracking-widest text-green-500">
              {isPyodideLoading ? "Pyodide Yükleniyor..." : "Pyodide Hazır"}
            </span>
          </div>
          <button
            onClick={() => router.push(`/mobile/${id}`)}
            title="Mobil görünüme geç"
            className="flex items-center gap-1.5 px-3 py-1 bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 hover:border-blue-500/50 text-zinc-500 hover:text-blue-400 rounded-full text-[9px] font-black uppercase tracking-widest transition-all"
          >
            <Smartphone size={10} />
            Mobil
          </button>
          <div className="w-8 h-8 rounded-full bg-zinc-800 border border-zinc-700 flex items-center justify-center text-[10px] font-black text-white">{userEmail?.charAt(0).toUpperCase() || '?'}</div>
        </div>
      </nav>



      <div className="flex-1 flex overflow-hidden relative flex-row">
        {/* Workspace Content - Always visible */}
        <div className="flex-[2] overflow-y-auto bg-[#0a0a0c] scrollbar-thin">
          <div className="w-full py-12 px-8 space-y-12">
            <div className="space-y-2">
              <h1 className="text-3xl font-black text-white tracking-tight">{task.title}</h1>
              <p className="text-zinc-500 text-sm font-medium leading-relaxed max-w-4xl">{task.description}</p>
            </div>

            <div className="space-y-6 pb-24">
              {task.steps && task.steps.length > 0 ? (
                task.steps.map((step, index) => {
                  const cellData = stepData[index] || { code: "", output: "", feedback: null };
                  const isActive = index === currentStepIndex;
                  const isCompleted = index < currentStepIndex;

                  return (
                    <div key={index} className={`flex gap-6 p-1 transition-all ${isActive ? 'opacity-100' : isCompleted ? 'opacity-90' : 'opacity-40 grayscale-[0.5]'}`}>
                      <div className="flex flex-col items-center gap-3 pt-4">
                        <div className={`w-8 h-8 rounded-xl flex items-center justify-center text-[11px] font-black transition-all duration-500 ${isActive
                          ? 'bg-blue-600 text-white shadow-lg shadow-blue-900/40 ring-4 ring-blue-500/10 scale-110'
                          : isCompleted
                            ? 'bg-green-500 text-white shadow-lg shadow-green-500/40 ring-4 ring-green-500/10'
                            : 'bg-zinc-800 text-zinc-500'
                          }`}>
                          {isCompleted ? <CheckCircle size={14} className="animate-in zoom-in duration-300" /> : index + 1}
                        </div>
                        <div className={`flex-1 w-px ${isCompleted ? 'bg-green-500/50' : 'bg-zinc-800'} group-last:hidden transition-colors duration-500`} />
                      </div>

                      <div className="flex-1 space-y-4">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <span className="px-2 py-0.5 bg-zinc-800 text-zinc-400 rounded text-[9px] font-black uppercase tracking-widest">{step.type}</span>
                            <span className="text-sm font-bold text-zinc-100">{step.goal}</span>
                          </div>
                          {isCompleted && <span className="text-[10px] font-bold text-green-500 uppercase tracking-widest flex items-center gap-1"><CheckCircle2 size={12} /> Tamamlandı</span>}
                        </div>
                        <div className={`rounded-2xl overflow-hidden ring-1 ${cellData.feedback?.validated ? 'ring-green-500/30' : 'ring-zinc-800'} bg-[#1e1e1e] flex flex-col`}>
                          <div className="h-[400px]">
                            <Editor
                              height="100%"
                              defaultLanguage="python"
                              theme="vs-dark"
                              value={cellData.code}
                              onChange={(v) => setStepData(p => ({ ...p, [index]: { ...(p[index] || { output: '' }), code: v || '' } }))}
                              onMount={(editor, monaco) => {
                                editor.updateOptions({ tabSize: 4, insertSpaces: true });
                                // Fix Monaco not rendering correctly inside flex containers
                                setTimeout(() => editor.layout(), 100);
                              }}
                              options={{
                                minimap: { enabled: false },
                                fontSize: 13,
                                padding: { top: 16 },
                                scrollBeyondLastLine: false,
                                wordWrap: 'on',
                                lineNumbers: 'on',
                                renderLineHighlight: 'line',
                                cursorBlinking: 'smooth',
                                smoothScrolling: true,
                                contextmenu: true,
                                quickSuggestions: { other: true, comments: false, strings: false },
                              }}
                            />
                          </div>

                          <div className="px-4 py-3 bg-zinc-900/50 border-t border-zinc-800 flex items-center justify-between">
                            <div className="flex gap-2">
                              <button
                                onClick={() => handleRunCell(index, cellData.code)}
                                disabled={isBusy}
                                className="flex items-center gap-2 px-4 py-1.5 bg-zinc-800 hover:bg-zinc-700 text-white rounded-lg text-[10px] font-bold uppercase tracking-wider transition-all border border-zinc-700 disabled:opacity-50"
                              >
                                {isRunning && !isValidating ? <Loader2 size={12} className="animate-spin" /> : <Play size={12} className="text-green-500 fill-green-500" />}
                                Çalıştır
                              </button>
                              <button
                                onClick={() => handleRunCell(index, cellData.code, true)}
                                disabled={isBusy}
                                className="flex items-center gap-2 px-4 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-[10px] font-bold uppercase tracking-wider transition-all shadow-lg shadow-blue-900/20 disabled:opacity-50"
                              >
                                {isValidating ? <Loader2 size={12} className="animate-spin" /> : <CheckCircle2 size={12} />}
                                Doğrula
                              </button>
                            </div>

                            <div className="flex gap-2">
                              <button
                                onClick={() => handleGetSolutionDraft(index)}
                                disabled={isBusy || isCodeLoading[index]}
                                className="flex items-center gap-2 px-3 py-1.5 bg-zinc-900/50 hover:bg-zinc-800 text-zinc-400 hover:text-white rounded-lg text-[9px] font-bold uppercase tracking-wider transition-all border border-zinc-800 disabled:opacity-50"
                              >
                                {isCodeLoading[index] ? <Loader2 size={12} className="animate-spin text-blue-400" /> : <Brain size={12} className="text-blue-400" />}
                                Çözüm Taslağı
                              </button>
                              <button
                                onClick={() => handleGetSampleCode(index)}
                                disabled={isBusy || isCodeLoading[index]}
                                className="flex items-center gap-2 px-3 py-1.5 bg-zinc-900/50 hover:bg-zinc-800 text-zinc-400 hover:text-white rounded-lg text-[9px] font-bold uppercase tracking-wider transition-all border border-zinc-800 disabled:opacity-50"
                              >
                                {isCodeLoading[index] ? <Loader2 size={12} className="animate-spin text-purple-400" /> : <Sparkles size={12} className="text-purple-400" />}
                                Örnek Kod
                              </button>
                            </div>
                          </div>
                        </div>
                        {cellData.output && (
                          <div className="bg-[#010409] border border-zinc-800 rounded-xl overflow-hidden flex flex-col">
                            <div className="px-4 py-2 bg-zinc-900/50 border-b border-zinc-800 flex items-center gap-2 text-[9px] font-bold text-zinc-500 uppercase"><Terminal size={10} /> Output</div>
                            <div className="p-4 font-mono text-xs text-zinc-400 whitespace-pre-wrap max-h-60 overflow-y-auto">{cellData.output}</div>
                          </div>
                        )}
                        
                        {cellData.feedback && (
                          <div className={`rounded-xl border p-4 animate-in fade-in slide-in-from-top-2 duration-300 ${cellData.feedback.validated ? 'bg-green-500/5 border-green-500/20' : 'bg-blue-500/5 border-blue-500/20'}`}>
                            <div className="flex items-start gap-3">
                              <div className={`mt-0.5 p-1 rounded-md ${cellData.feedback.validated ? 'bg-green-500/20 text-green-500' : 'bg-blue-500/20 text-blue-400'}`}>
                                {cellData.feedback.validated ? <CheckCircle2 size={12} /> : <MessageSquare size={12} />}
                              </div>
                              <div className="space-y-1">
                                <div className={`text-[10px] font-black uppercase tracking-widest ${cellData.feedback.validated ? 'text-green-500' : 'text-blue-400'}`}>
                                  {cellData.feedback.validated ? 'Başarılı' : 'Mentor İpucu'}
                                </div>
                                <div className="text-xs text-zinc-300 leading-relaxed italic">
                                  {cellData.feedback.feedback?.replace("ONAYLANDI", "").replace("VALIDATED", "").trim() || cellData.feedback.message}
                                </div>
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })
              ) : (
                <div className="py-20 text-center border-2 border-dashed border-zinc-800 rounded-3xl">
                  <p className="text-zinc-500 font-bold uppercase tracking-widest text-xs">No instructions found for this task.</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Details & Variables Sidebar - Always visible */}
        <div className="flex-1 border-l border-zinc-800 bg-[#0d1117] flex flex-col shrink-0">
          <div className="flex border-b border-zinc-800 bg-[#161b22]">
            <button
              onClick={() => setActiveTab("details")}
              className={`flex-1 flex items-center justify-center gap-2 py-4 text-[10px] font-black uppercase tracking-widest transition-all ${activeTab === 'details' ? 'text-blue-500 bg-[#0d1117] border-b-2 border-b-blue-500' : 'text-zinc-500 hover:text-zinc-300'}`}
            >
              <Target size={14} />Talimatlar
            </button>
            <button
              onClick={() => setActiveTab("variables")}
              className={`flex-1 flex items-center justify-center gap-2 py-4 text-[10px] font-black uppercase tracking-widest transition-all ${activeTab === 'variables' ? 'text-green-500 bg-[#0d1117] border-b-2 border-b-green-500' : 'text-zinc-500 hover:text-zinc-300'}`}
            >
              <Activity size={14} />Veri
            </button>
          </div>
          <div className="flex-1 overflow-hidden relative">
            <div className="h-full bg-[#0d1117]">
              {activeTab === "details" && <div className="h-full p-6 flex flex-col"><DetailsInspector step={task?.steps[currentStepIndex] || null} stepIndex={currentStepIndex} totalSteps={task?.steps.length} /></div>}
              {activeTab === "variables" && <div className="h-full p-6 flex flex-col"><VariableInspector liveData={liveVariables} pinnedDataset={task?.dataset} onPreview={handlePreview} previewData={previewData} /></div>}
            </div>
          </div>

        <div className="p-6 border-t border-zinc-800 bg-zinc-950/50 space-y-3 mt-auto">
          <div className="flex items-center gap-3 px-4 py-3 bg-blue-600/5 border border-blue-500/20 rounded-xl">
            <Target size={14} className="text-blue-500" />
            <div className="flex-1">
              <div className="text-[10px] font-black text-white uppercase tracking-widest">Focus Mode</div>
              <div className="text-[9px] text-zinc-500 font-bold uppercase">AI Chat Disabled</div>
            </div>
          </div>
          <p className="text-[9px] text-zinc-600 font-bold uppercase text-center tracking-widest leading-relaxed">
            Hücre bazlı butonları kullanarak<br />ilerlemeye devam edebilirsiniz.
          </p>
        </div>
      </div>
    </div>
    <footer className="h-8 bg-[#0d1117] border-t border-zinc-800 px-6 flex items-center justify-between text-[9px] font-black text-zinc-500 uppercase tracking-[0.2em] shrink-0">
      <div className="flex gap-6 items-center">
        <div className="flex items-center gap-2">
          <span>Progress: {Math.round((currentStepIndex / (task?.steps.length || 5)) * 100)}%</span>
          <div className="w-40 h-1.5 bg-zinc-800 rounded-full overflow-hidden">
            <div className="h-full bg-blue-600 transition-all duration-1000" style={{ width: `${(currentStepIndex / (task?.steps.length || 5)) * 100}%` }} />
          </div>
        </div>
        <div className="w-px h-3 bg-zinc-800" />
        <span>Active Cell: {currentStepIndex + 1} / {task?.steps.length || 5}</span>
      </div>
      <div className="flex gap-4 font-mono opacity-50 uppercase"><span>{task?.dataset}</span><span>Datascience Guided Notebook v4.0</span></div>
    </footer>
  </div>
);
}
