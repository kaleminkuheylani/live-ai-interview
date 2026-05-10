import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Gizlilik Sözleşmesi | Veri Güvenliği Politikamız",
  description: "DataScienceTutor kullanıcı verilerinin nasıl korunduğu, hangi verilerin toplandığı ve AI mentorluk hizmeti sırasında veri güvenliğinin nasıl sağlandığı hakkında bilgi edinin.",
  keywords: ["veri gizliliği", "privacy policy", "data science tutor güvenli mi", "kvkk veri bilimci eğitimi"],
};

export default function PrivacyLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
