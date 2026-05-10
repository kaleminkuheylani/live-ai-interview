"use client";
import React, { useState, useEffect, useRef, Suspense } from "react";
import Header from "@/components/Header";
import { 
  Send, 
  Terminal, 
  Code, 
  MessageSquare, 
  LogOut, 
  Zap, 
  BrainCircuit,
  CheckCircle2,
  XCircle,
  Clock,
  Play
} from "lucide-react";
import Editor from "@monaco-editor/react";
import { useRouter, useSearchParams } from "next/navigation";

function InterviewRoomContent() {
  const searchParams = useSearchParams();
  const questionId = searchParams.get("id");
  const [messages, setMessages] = useState<any[]>([]);
  const [code, setCode] = useState("");
  const [output, setOutput] = useState("");
  const [lintError, setLintError] = useState<string | null>(null);
  const [ws, setWs] = useState<WebSocket | null>(null);
  const [loading, setLoading] = useState(true);
  const [currentQuestion, setCurrentQuestion] = useState<any>(null);
  const [isIdle, setIsIdle] = useState(false);
  const [canContinue, setCanContinue] = useState(false);
  const [isCompleted, setIsCompleted] = useState(false);
  const [isLocked, setIsLocked] = useState(false);
  const [debugMode, setDebugMode] = useState(false);
  const idleTimerRef = useRef<any>(null);
  const router = useRouter();

  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
  const WS_URL = API_URL.replace("http", "ws");

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      router.push("/login");
      return;
    }

    const wsUrl = `${WS_URL}/interview/ws?token=${token}`;
    console.log("Attempting to connect to Interview WS:", wsUrl);
    const socket = new WebSocket(wsUrl);

    socket.onopen = () => {
      console.log("Connected to Interview WS");
      socket.send(JSON.stringify({ 
        action: "start",
        question_id: questionId
      }));
      setLoading(false);
    };

    socket.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      console.log("WS Msg:", msg);

      if (msg.type === "question") {
        setCurrentQuestion(msg.data);
        setCanContinue(false);
        setIsLocked(false);
        setMessages(prev => [
          ...prev, 
          { role: "ai", text: msg.data.text, type: "question" }
        ]);
        
        if (msg.data.dataset_info) {
          setMessages(prev => [
            ...prev, 
            { role: "system", text: `📊 ${msg.data.dataset_info}`, type: "info", passed: true }
          ]);
        }

        if (msg.data.starter_code) setCode(msg.data.starter_code);
        setOutput("");
      } else if (msg.type === "lint") {
        setLintError(msg.data.error);
      } else if (msg.type === "test_result") {
        setIsIdle(false);
        setOutput(JSON.stringify(msg.data.details, null, 2));
        setMessages(prev => [...prev, { 
          role: "system", 
          text: msg.data.passed ? "✅ Testler başarıyla geçti! AI mentorunuz yeni adımı hazırlıyor..." : "❌ Bazı testler başarısız oldu. Lütfen kodunuzu düzeltin.",
          passed: msg.data.passed 
        }]);
      } else if (msg.type === "ai_follow_up") {
        setIsIdle(false);
        setMessages(prev => [...prev, { role: "ai", text: msg.data.text, type: "follow-up" }]);
        if (msg.data.can_continue) setCanContinue(true);
      } else if (msg.type === "lock_editor") {
        setIsLocked(msg.data);
      } else if (msg.type === "completion") {
        setIsIdle(false);
        setIsCompleted(true);
        setIsLocked(true);
        setMessages(prev => [...prev, { role: "system", text: msg.data.text, type: "completion", summary: msg.data.summary }]);
      } else if (msg.type === "error") {
        setIsIdle(false);
        alert(msg.data);
        router.push("/market");
      }
    };

    socket.onerror = (err) => {
      console.error("WS Connection Error:", err);
      setLoading(false);
      setMessages(prev => [...prev, { role: "system", text: "Bağlantı hatası oluştu. Lütfen sayfayı yenileyin veya aboneliğinizi kontrol edin.", passed: false }]);
    };

    socket.onclose = () => {
      console.log("Disconnected from Interview WS");
    };

    setWs(socket);

    // Timeout loading if it takes too long
    const timeout = setTimeout(() => {
      if (loading) setLoading(false);
    }, 10000);

    return () => {
      socket.close();
      clearTimeout(timeout);
    };
  }, [WS_URL, router, questionId]);

  // Idle Detection
  useEffect(() => {
    if (idleTimerRef.current) clearTimeout(idleTimerRef.current);
    
    // Only trigger if code changed and not completed
    if (code && ws && ws.readyState === WebSocket.OPEN && !isCompleted) {
      idleTimerRef.current = setTimeout(() => {
        setIsIdle(true);
        console.log("Idle detected, triggering auto-check...");
        ws.send(JSON.stringify({ action: "idle_check" }));
      }, 3000); // Reduced to 3 seconds for snappier feel
    }

    return () => clearTimeout(idleTimerRef.current);
  }, [code, ws, isCompleted]);

  const handleCodeChange = (value: string | undefined) => {
    if (isCompleted) return;
    const newCode = value || "";
    setCode(newCode);
    setIsIdle(false); // Reset idle state on typing
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ action: "code_update", code: newCode }));
    }
  };

  const handleNextQuestion = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ action: "next_question" }));
    }
  };

  const handleLeave = async () => {
    if (ws) {
      ws.send(JSON.stringify({ action: "leave" }));
      ws.close();
    }
    
    // Track completion/usage for trial limits
    try {
      const token = localStorage.getItem("token");
      const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
      await fetch(`${API_URL}/interview/complete`, {
        method: "POST",
        headers: { "Authorization": `Bearer ${token}` }
      });
    } catch (e) {
      console.error("Usage tracking failed:", e);
    }
    
    router.push("/interview");
  };

  if (loading) {
    return (
      <div className="h-screen bg-[#0a0a0c] flex flex-col items-center justify-center text-indigo-500">
        <Zap className="animate-pulse mb-4" size={48} />
        <span className="text-[10px] font-black uppercase tracking-[0.3em]">Mülakat Odası Hazırlanıyor...</span>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col bg-[#0a0a0c] text-zinc-300 font-sans overflow-hidden selection:bg-indigo-500/30">
      {/* Navbar */}
      <nav className="h-14 border-b border-zinc-800 bg-[#0d1117] flex items-center justify-between px-6 shrink-0 z-50">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="bg-indigo-600 p-1.5 rounded-lg shadow-lg shadow-indigo-900/20">
              <BrainCircuit size={18} className="text-white" />
            </div>
            <span className="text-sm font-black uppercase tracking-tighter text-white">Master<span className="text-indigo-500">Interview</span></span>
          </div>
          <div className="h-4 w-px bg-zinc-800 mx-2" />
          <div className="flex items-center gap-2 text-[10px] font-bold text-zinc-500 uppercase tracking-widest">
            <Clock size={12} className="text-blue-500" />
            <span>Canlı Mülakat Oturumu</span>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <button 
            onClick={() => setDebugMode(!debugMode)}
            className={`px-3 py-1 rounded-lg border text-[9px] font-black uppercase tracking-widest transition-all ${
              debugMode ? "bg-red-500/10 border-red-500/50 text-red-500" : "bg-zinc-900 border-zinc-800 text-zinc-600"
            }`}
          >
            Debug {debugMode ? "ON" : "OFF"}
          </button>
          <div className="flex items-center gap-2 px-3 py-1.5 bg-indigo-500/10 border border-indigo-500/20 rounded-full">
            <Zap size={12} className="text-indigo-500 fill-indigo-500" />
            <span className="text-[9px] font-black uppercase tracking-widest text-indigo-400 italic">AI Powered</span>
          </div>
          <button 
            onClick={handleLeave}
            className="flex items-center gap-2 px-4 py-1.5 bg-zinc-900 hover:bg-red-500/10 text-zinc-500 hover:text-red-500 border border-zinc-800 hover:border-red-500/30 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all"
          >
            <LogOut size={14} />
            Terket
          </button>
        </div>
      </nav>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Chat / Question Sidebar */}
        <div className="w-[450px] border-r border-zinc-800 bg-[#0d1117] flex flex-col shrink-0">
          <div className="p-4 border-b border-zinc-800 bg-zinc-900/30 flex items-center gap-2">
            <MessageSquare size={16} className="text-indigo-500" />
            <span className="text-[10px] font-black uppercase tracking-widest text-zinc-400">Mülakat Akışı</span>
          </div>
          
          <div className="flex-1 overflow-y-auto p-6 space-y-6 scrollbar-thin">
            {messages.map((m, i) => (
              <div key={i} className={`flex flex-col gap-2 ${m.role === 'ai' ? 'items-start' : 'items-end'}`}>
                <div className={`max-w-[90%] p-4 rounded-2xl text-sm leading-relaxed ${
                  m.role === 'ai' 
                    ? 'bg-zinc-900 border border-zinc-800 text-zinc-200' 
                    : m.role === 'system'
                      ? m.passed ? 'bg-emerald-500/10 border border-emerald-500/20 text-emerald-400' : 'bg-red-500/10 border border-red-500/20 text-red-400'
                      : 'bg-indigo-600 text-white'
                }`}>
                  <div className="flex items-center gap-2 mb-2">
                     {m.role === 'ai' && <BrainCircuit size={14} className="text-indigo-400" />}
                     {m.role === 'system' && (m.passed ? <CheckCircle2 size={14} /> : <XCircle size={14} />)}
                     <span className="text-[9px] font-black uppercase tracking-widest opacity-50">
                       {m.role === 'ai' ? 'AI Mentor' : m.role === 'system' ? 'Sistem' : 'Siz'}
                     </span>
                  </div>
                  {m.text}
                  {m.type === 'completion' && (
                    <div className="mt-4 p-4 bg-white/10 rounded-xl border border-white/20">
                      <div className="text-xl font-black mb-1">{m.summary}</div>
                      <button 
                        onClick={handleLeave}
                        className="w-full mt-2 py-3 bg-white text-black rounded-xl font-black uppercase tracking-widest text-[10px] hover:bg-zinc-200 transition-all"
                      >
                        Çıkış Yap
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))}

          </div>

          {/* Chat Input for Answering Conceptual Questions */}
          <div className="p-6 border-t border-zinc-800 bg-zinc-950/50">
            {!isCompleted && (
              <form 
                onSubmit={(e) => {
                  e.preventDefault();
                  const form = e.target as HTMLFormElement;
                  const input = form.elements.namedItem("chat-input") as HTMLInputElement;
                  if (input.value.trim() && ws && ws.readyState === WebSocket.OPEN) {
                    setMessages(prev => [...prev, { role: "user", text: input.value }]);
                    ws.send(JSON.stringify({ action: "answer", text: input.value }));
                    input.value = "";
                  }
                }}
                className="relative group mb-4"
              >
                <div className="absolute -inset-1 bg-gradient-to-r from-indigo-600 to-blue-600 rounded-xl blur opacity-20 group-focus-within:opacity-40 transition-all"></div>
                <div className="relative bg-zinc-900 border border-zinc-800 rounded-xl flex items-center overflow-hidden">
                  <input 
                    name="chat-input"
                    type="text" 
                    placeholder="Mentorun sorusuna cevap yaz..." 
                    className="flex-1 bg-transparent border-none focus:ring-0 px-4 py-3 text-sm text-white placeholder:text-zinc-600"
                  />
                  <button 
                    type="submit"
                    className="p-3 text-indigo-500 hover:text-white transition-colors"
                  >
                    <Send size={18} />
                  </button>
                </div>
              </form>
            )}
            <div className="relative group">
               <div className="absolute -inset-1 bg-gradient-to-r from-indigo-600 to-blue-600 rounded-xl blur opacity-10"></div>
               <div className="relative bg-zinc-900/50 border border-zinc-800/50 rounded-xl p-3 flex items-center justify-between">
                 <div className="flex items-center gap-3">
                   <div className={`w-2 h-2 rounded-full ${isIdle ? 'bg-indigo-500 animate-pulse' : 'bg-emerald-500'}`}></div>
                   <span className="text-[9px] font-bold text-zinc-500 uppercase tracking-widest">
                     {isIdle ? 'AI Analiz Ediyor...' : 'AI Sizi İzliyor...'}
                   </span>
                 </div>
               </div>
            </div>
          </div>
        </div>

        {/* Code Editor Area */}
        <div className="flex-1 flex flex-col bg-[#0a0a0c]">
          <div className="flex-1 relative flex flex-col">
            <div className="h-10 border-b border-zinc-800 bg-[#161b22] flex items-center justify-between px-6 shrink-0">
               <div className="flex items-center gap-2 text-[10px] font-black uppercase tracking-widest text-zinc-500">
                 <Code size={12} />
                 <span>solution.py</span>
                 {isLocked && (
                   <div className="ml-2 flex items-center gap-1 text-amber-500 bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">
                     <Clock size={10} />
                     <span className="text-[8px]">Mülakat Sorusu Yanıtlanıyor (Kilitli)</span>
                   </div>
                 )}
               </div>
               <div className="flex items-center gap-4">
                 {isIdle && (
                   <div className="flex items-center gap-2 text-indigo-400 animate-pulse">
                     <BrainCircuit size={12} />
                     <span className="text-[9px] font-black uppercase tracking-widest">AI Analiz Ediyor...</span>
                   </div>
                 )}
                 {lintError && (
                   <div className="flex items-center gap-2 text-red-400 text-[10px] font-bold">
                     <XCircle size={12} />
                     <span>{lintError}</span>
                   </div>
                 )}
               </div>
            </div>
            
            <div className="flex-1 bg-[#1e1e1e]">
              <Editor
                height="100%"
                defaultLanguage="python"
                theme="vs-dark"
                value={code}
                onChange={handleCodeChange}
                options={{
                  minimap: { enabled: false },
                  fontSize: 14,
                  padding: { top: 20 },
                  scrollBeyondLastLine: false,
                  wordWrap: 'on',
                  cursorBlinking: 'smooth',
                  smoothScrolling: true,
                  lineNumbers: 'on',
                  renderLineHighlight: 'all',
                  fontFamily: 'Fira Code, monospace',
                  readOnly: isLocked
                }}
              />
            </div>
            
            {/* Debug Layer */}
            {debugMode && (
              <div className="absolute inset-x-0 bottom-0 p-4 bg-zinc-950/90 border-t border-red-500/20 max-h-[200px] overflow-y-auto z-[100] backdrop-blur-md">
                <h4 className="text-red-500 text-[9px] font-black uppercase mb-2">Live WS Debug</h4>
                <div className="grid grid-cols-2 gap-4 font-mono text-[9px]">
                  <div>
                    <span className="text-zinc-500">Current Question:</span>
                    <pre className="text-zinc-400">{JSON.stringify(currentQuestion, null, 2)}</pre>
                  </div>
                  <div>
                    <span className="text-zinc-500">Last Output:</span>
                    <pre className="text-zinc-400">{output}</pre>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Terminal / Output */}
          <div className="h-1/3 border-t border-zinc-800 bg-[#010409] flex flex-col shrink-0">
            <div className="h-10 border-b border-zinc-800 bg-zinc-900/50 flex items-center px-6 justify-between">
              <div className="flex items-center gap-2 text-[10px] font-black uppercase tracking-widest text-zinc-500">
                <Terminal size={12} />
                <span>Test & Analysis Output</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="flex items-center gap-1.5 px-2 py-1 bg-zinc-800 rounded text-[9px] font-bold text-zinc-400">
                  <Play size={10} className="text-emerald-500" />
                  Auto-Run Enabled
                </div>
              </div>
            </div>
            <div className="flex-1 p-6 overflow-y-auto font-mono text-xs text-zinc-400 scrollbar-thin">
               {output ? (
                 <pre className="whitespace-pre-wrap">
                   {typeof output === 'string' 
                     ? output 
                     : (output as any).stderr || (output as any).stdout || JSON.stringify(output, null, 2)}
                 </pre>
               ) : (
                 <div className="h-full flex flex-col items-center justify-center opacity-30 gap-3 grayscale">
                   <Terminal size={32} />
                   <span className="text-[10px] font-black uppercase tracking-widest">Bekleniyor...</span>
                 </div>
               )}
            </div>
          </div>
        </div>
      </div>

      {/* Footer Status Bar */}
      <footer className="h-8 border-t border-zinc-800 bg-[#0d1117] px-6 flex items-center justify-between text-[9px] font-black text-zinc-500 uppercase tracking-[0.2em] shrink-0">
        <div className="flex gap-6 items-center">
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${ws?.readyState === WebSocket.OPEN ? 'bg-emerald-500' : 'bg-red-500 animate-pulse'}`}></div>
            <span>WebSocket: {ws?.readyState === WebSocket.OPEN ? 'Connected' : 'Disconnected'}</span>
          </div>
          <div className="w-px h-3 bg-zinc-800" />
          <span>Status: {isIdle ? 'Analyzing...' : 'Typing...'}</span>
        </div>
        <div className="flex gap-4 font-mono opacity-50">
          <span>{currentQuestion?.id || 'IDLE'}</span>
          <span>Interview Engine v1.0</span>
        </div>
      </footer>
    </div>
  );
}

export default function InterviewRoomPage() {
  return (
    <Suspense fallback={
      <div className="h-screen bg-[#0a0a0c] flex flex-col items-center justify-center text-indigo-500">
        <Zap className="animate-pulse mb-4" size={48} />
        <span className="text-[10px] font-black uppercase tracking-[0.3em]">Oturum Hazırlanıyor...</span>
      </div>
    }>
      <InterviewRoomContent />
    </Suspense>
  );
}
