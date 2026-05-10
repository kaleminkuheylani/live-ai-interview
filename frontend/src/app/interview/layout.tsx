import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AI Veri Bilimi Mülakat Odası | Data Science Mock Interview",
  description: "Gerçek veri seti senaryoları ve AI mentor eşliğinde veri bilimi mülakatlarına hazırlanın. SQL, Python, İstatistik ve Makine Öğrenmesi sorularını uygulamalı çözün.",
  keywords: [
    "data science interview preparation online",
    "veri bilimi mülakat soruları",
    "ai mock interview data science",
    "python coding interview practice",
    "machine learning interview questions python",
    "veri bilimci iş görüşmesi hazırlık"
  ],
};

export default function InterviewLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
