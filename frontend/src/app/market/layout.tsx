import { Metadata } from 'next';

export const metadata: Metadata = {
  title: "Aylık Abonelik Paketleri | AI Mentorluk & Kod Doğrulama",
  description: "DataScienceTutor marketinde ihtiyacınıza uygun abonelik paketini seçin. Starter, Pro ve Master seçenekleriyle AI mentorluk ve sınırsız kod doğrulama hizmetlerinden faydalanın.",
  keywords: [
    "veri bilimi abonelik",
    "ai mentorluk paketleri",
    "python kod doğrulama ücreti",
    "data science tutor pricing",
    "ai interview preparation cost",
    "online data science learning subscription"
  ],
};

export default function MarketLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>;
}
