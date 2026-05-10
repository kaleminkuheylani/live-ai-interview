import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Kullanım Şartları | Hizmet Koşulları",
  description: "DataScienceTutor platformu kullanım kuralları, abonelik şartları ve AI mentorluk hizmeti kullanım koşulları hakkında detaylı bilgi.",
  keywords: ["kullanım şartları", "terms of service", "abonelik kuralları", "veri bilimi platformu sözleşmesi"],
};

export default function TermsLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
