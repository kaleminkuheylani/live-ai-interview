import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Bulut Tabanlı Python Çalışma Ortamı | Interactive Workspace",
  description: "Kurulum gerektirmeden tarayıcınızda Python ve Veri Bilimi projeleri geliştirin. AI mentor desteğiyle kodlarınızı anlık olarak analiz edin ve hataları öğrenin.",
  keywords: [
    "online python coding environment",
    "bulut tabanlı python editörü",
    "interaktif veri bilimi çalışma alanı",
    "python data science practice platform",
    "ai powered coding workspace"
  ],
};

export default function WorkspaceLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
