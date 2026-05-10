"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { BookOpen, Trophy, Clock, ChevronRight, BarChart2, Database, BrainCircuit, Lock } from "lucide-react";

interface Step {
  type: string;
  goal: string;
}

interface Task {
  id: string;
  title: string;
  difficulty: string;
  description: string;
  steps: Step[];
}

const TasksFeed: React.FC = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem("token");
    const hasToken = token !== null && token !== "undefined" && token !== "null" && token !== "";
    setIsAuthenticated(!!hasToken);

    const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

    fetch(`${API_URL}/tutor/status`, {
      headers: hasToken ? { "Authorization": `Bearer ${token}` } : {}
    })
      .then(res => res.json())
      .then(data => {
        setTasks(data.all_tasks || []);
        setLoading(false);
      })
      .catch(err => {
        console.error("Task fetch error:", err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-pulse">
        {[1, 2, 3].map(i => (
          <div key={i} className="h-48 bg-zinc-900/50 rounded-2xl border border-zinc-800" />
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {tasks.map((task, index) => {
        const isLocked = !isAuthenticated && index > 0;

        return (
          <div
            key={task.id}
            onClick={() => {
              if (isLocked) {
                router.push("/login");
              } else {
                router.push(`/workspace/${task.id}`);
              }
            }}
            className={`group relative bg-zinc-900 border border-zinc-800 rounded-2xl p-6 transition-all cursor-pointer overflow-hidden shadow-xl ${isLocked ? 'opacity-60 grayscale-[0.5] hover:border-zinc-700' : 'hover:border-blue-500/50'
              }`}
          >
            {isLocked && (
              <div className="absolute inset-0 z-20 flex items-center justify-center bg-black/20 backdrop-blur-[1px]">
                <div className="bg-zinc-800/80 p-3 rounded-full border border-zinc-700 shadow-2xl">
                  <Lock size={24} className="text-zinc-400" />
                </div>
              </div>
            )}

            {/* Decorative background element */}
            <div className="absolute -right-4 -top-4 w-24 h-24 bg-blue-600/5 rounded-full blur-2xl group-hover:bg-blue-600/10 transition-all" />

            <div className="flex justify-between items-start mb-4">
              <div className={`p-2 rounded-xl bg-opacity-10 ${task.difficulty === 'Beginner' ? 'bg-green-500 text-green-400' :
                  task.difficulty === 'Intermediate' ? 'bg-yellow-500 text-yellow-400' :
                    'bg-red-500 text-red-400'
                }`}>
                {task.id.includes('exploration') ? <BarChart2 size={24} /> :
                  task.id.includes('slicing') ? <Database size={24} /> :
                    task.id.includes('manipulation') ? <BrainCircuit size={24} /> :
                      <BookOpen size={24} />}
              </div>
              <div className="flex flex-col items-end gap-1">
                <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-1 rounded-md ${task.difficulty === 'Beginner' ? 'bg-green-500/10 text-green-500 border border-green-500/20' :
                    task.difficulty === 'Intermediate' ? 'bg-yellow-500/10 text-yellow-500 border border-yellow-500/20' :
                      'bg-red-500/10 text-red-500 border border-red-500/20'
                  }`}>
                  {task.difficulty}
                </span>
                {isLocked && (
                  <span className="text-[8px] font-black bg-indigo-500 text-white px-1.5 py-0.5 rounded uppercase tracking-tighter">Kayıt Gerekli</span>
                )}
              </div>
            </div>

            <h3 className="text-lg font-bold text-white mb-2 group-hover:text-blue-400 transition-colors">
              {task.title}
            </h3>
            <p className="text-sm text-zinc-400 line-clamp-2 mb-6">
              {task.description}
            </p>

            <div className="flex items-center gap-4 text-xs text-zinc-500">
              <div className="flex items-center gap-1.5">
                <BookOpen size={14} />
                <span>{task.steps.length} Adım</span>
              </div>
              <div className="flex items-center gap-1.5">
                <Trophy size={14} />
                <span>100 XP</span>
              </div>
              <div className="ml-auto group-hover:translate-x-1 transition-transform text-blue-500">
                {isLocked ? <span className="text-zinc-500 text-[10px] font-bold uppercase">Kilitli</span> : <ChevronRight size={18} />}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default TasksFeed;
