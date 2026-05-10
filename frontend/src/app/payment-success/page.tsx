"use client";

import React, { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Header from "@/components/Header";
import { CheckCircle, Loader2, ArrowRight } from "lucide-react";

function PaymentSuccessContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
  const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

  useEffect(() => {
    const token = searchParams.get("token");
    if (!token) {
      setStatus("error");
      return;
    }

    const verifyPayment = async () => {
      try {
        const authToken = localStorage.getItem("token");
        const res = await fetch(`${API_URL}/tutor/verify-payment?token=${token}`, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${authToken}`
          }
        });
        
        if (res.ok) {
          setStatus("success");
        } else {
          setStatus("error");
        }
      } catch (err) {
        console.error("Verification failed:", err);
        setStatus("error");
      }
    };

    verifyPayment();
  }, [searchParams, API_URL]);

  return (
    <div className="max-w-md w-full bg-zinc-900 border border-zinc-800 rounded-[3rem] p-12 text-center shadow-2xl">
      {status === "loading" && (
        <div className="flex flex-col items-center">
          <Loader2 size={64} className="text-blue-500 animate-spin mb-6" />
          <h1 className="text-3xl font-black mb-4">Ödeme Doğrulanıyor</h1>
          <p className="text-zinc-500">Lütfen bekleyin, işleminiz tamamlanıyor...</p>
        </div>
      )}

      {status === "success" && (
        <div className="flex flex-col items-center">
          <div className="w-20 h-20 bg-green-500/20 rounded-full flex items-center justify-center mb-6">
            <CheckCircle size={48} className="text-green-500" />
          </div>
          <h1 className="text-3xl font-black mb-4">Ödeme Başarılı!</h1>
          <p className="text-zinc-500 mb-10">Aboneliğiniz aktif edildi. Mentorluk desteğini hemen kullanmaya başlayabilirsiniz.</p>
          
          <button 
            onClick={() => router.push("/")}
            className="w-full py-4 bg-white text-black rounded-2xl font-black uppercase tracking-widest text-xs flex items-center justify-center gap-2 hover:bg-zinc-200 transition-colors"
          >
            Eğitime Başla <ArrowRight size={16} />
          </button>
        </div>
      )}

      {status === "error" && (
        <div className="flex flex-col items-center">
          <div className="w-20 h-20 bg-red-500/20 rounded-full flex items-center justify-center mb-6">
            <span className="text-red-500 text-4xl">!</span>
          </div>
          <h1 className="text-3xl font-black mb-4">Hata Oluştu</h1>
          <p className="text-zinc-500 mb-10">Ödeme doğrulanırken bir sorun oluştu. Lütfen destek ekibi ile iletişime geçin.</p>
          
          <button 
            onClick={() => router.push("/market")}
            className="w-full py-4 bg-zinc-800 text-white rounded-2xl font-black uppercase tracking-widest text-xs hover:bg-zinc-700 transition-colors"
          >
            Markete Geri Dön
          </button>
        </div>
      )}
    </div>
  );
}

export default function PaymentSuccessPage() {
  return (
    <div className="min-h-screen bg-black text-white font-sans flex flex-col">
      <Header />
      <main className="flex-1 flex items-center justify-center p-6">
        <Suspense fallback={
          <div className="max-w-md w-full bg-zinc-900 border border-zinc-800 rounded-[3rem] p-12 text-center shadow-2xl">
            <Loader2 size={64} className="text-blue-500 animate-spin mb-6 mx-auto" />
            <h1 className="text-3xl font-black mb-4">Yükleniyor...</h1>
          </div>
        }>
          <PaymentSuccessContent />
        </Suspense>
      </main>
    </div>
  );
}
