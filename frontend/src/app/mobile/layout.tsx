import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Mobile Workspace | DataScienceTutor",
  description: "Python data science workspace optimized for mobile devices.",
  viewport: {
    width: "device-width",
    initialScale: 1,
    maximumScale: 1,
    userScalable: false,
  },
};

export default function MobileLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>;
}
