import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: {
    default: "AI Data Science Tutor & Interview Prep | Uygulamalı Veri Bilimi Eğitimi",
    template: "%s | DataScienceTutor"
  },
  description: "Master Data Science with an AI mentor. Practice Python, Pandas, and Scikit-learn through real projects. High-performance data science interview preparation and skill assessment platform.",
  keywords: [
    "data science interview preparation online",
    "python data science practice platform",
    "AI data science tutor",
    "data science skill gap analysis",
    "learn data science with AI mentor",
    "data science mock interview online",
    "AI powered data science learning",
    "data science skill assessment platform",
    "python data science projects online",
    "data science interview practice platform",
    "veri bilimi mülakat soruları",
    "data science mülakat hazırlık",
    "yapay zeka destekli veri bilimi eğitimi",
    "python veri bilimi öğren",
    "data scientist nasıl olunur",
    "data science coding environment online",
    "machine learning interview questions python",
    "data science curriculum online free",
    "pandas numpy interview questions",
    "python for data science beginners",
    "data science career path online",
    "learn python data science free",
    "scikit-learn interview questions",
    "data science coding challenge platform",
    "veri bilimi kariyer yolu",
    "pandas numpy öğren proje ile",
    "makine öğrenmesi soru cevap",
    "veri bilimi sertifika programı",
    "python coding ortamı online",
    "veri bilimi aylık paket",
    "yapay zeka mentorluk",
    "online python kursu",
    "uygulamalı veri bilimi projeleri",
    "ai kod doğrulama",
    "sıfırdan veri bilimi öğrenme",
    "veri bilimci yol haritası",
    "interaktif veri analizi eğitimi",
    "python starter tutorial",
    "online python coding environment",
    "python tutorial for beginners",
    "data science",
    "google data analytics certification"
  ],
  authors: [{ name: "DataScienceTutor" }],
  metadataBase: new URL("https://datasciencetutor.cloud"),
  alternates: {
    canonical: "https://datasciencetutor.cloud",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  openGraph: {
    title: "Uygulamalı Veri Bilimi Eğitimi | DataScienceTutor",
    description: "Sıfırdan başlayarak proje geliştirerek veri bilimci olun. AI destekli öğrenme deneyimi.",
    url: "https://datasciencetutor.cloud",
    siteName: "Datascience Tutor",
    images: [
      {
        url: "/hero.png",
        width: 1200,
        height: 630,
        alt: "DataScienceTutor - AI Destekli Veri Bilimi Eğitimi",
      },
    ],
    locale: "tr_TR",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "DataScienceTutor | Yapay Zekayı Proje Yaparak Öğrenin",
    description: "Python ve gerçek verilerle AI dünyasına adım atın.",
    images: ["/hero.png"],
  },
  verification: {
    google: "QOzyuBwv1GGRa-vby-FMlpekJLtdQX-S9fs6ZH-L8rk",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="tr"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify([
              {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": "DataScienceTutor",
                "url": "https://datasciencetutor.cloud",
                "potentialAction": {
                  "@type": "SearchAction",
                  "target": "https://datasciencetutor.cloud/workspace?q={search_term_string}",
                  "query-input": "required name=search_term_string"
                }
              },
              {
                "@context": "https://schema.org",
                "@type": "Course",
                "name": "AI-Powered Data Science Learning & Interview Prep",
                "description": "Master data science with an AI mentor. Practice Python, Pandas, and Scikit-learn through real projects and prepare for high-stakes interviews.",
                "provider": {
                  "@type": "Organization",
                  "name": "DataScienceTutor",
                  "sameAs": "https://datasciencetutor.cloud"
                },
                "educationalLevel": "Beginner",
                "offers": {
                  "@type": "Offer",
                  "price": "0",
                  "priceCurrency": "TRY",
                  "category": "Free"
                }
              },
              {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                  {
                    "@type": "Question",
                    "name": "Platform tamamen ücretsiz mi?",
                    "acceptedAnswer": {
                      "@type": "Answer",
                      "text": "Eğitim içeriklerine ve çalışma alanına erişim her zaman ücretsizdir. Sadece AI mentorun kod doğrulama hizmeti için abonelik paketleri kullanılmaktadır."
                    }
                  },
                  {
                    "@type": "Question",
                    "name": "İndirme yapmam gerekiyor mu?",
                    "acceptedAnswer": {
                      "@type": "Answer",
                      "text": "Hayır. Bulut tabanlı sandbox ortamımız sayesinde Python kodları doğrudan tarayıcıda çalışır."
                    }
                  },
                  {
                    "@type": "Question",
                    "name": "AI Mentor nasıl çalışır?",
                    "acceptedAnswer": {
                      "@type": "Answer",
                      "text": "Kodunuzu yazdığınızda AI mentorunuz mantık hatalarını denetler, teknik ipuçları verir ve adımları onaylar."
                    }
                  }
                ]
              },
              {
                "@context": "https://schema.org",
                "@type": "SoftwareApplication",
                "name": "DataScienceTutor AI",
                "operatingSystem": "Web Browser",
                "applicationCategory": "EducationApplication",
                "offers": {
                  "@type": "Offer",
                  "price": "0",
                  "priceCurrency": "TRY"
                }
              }
            ])
          }}
        />
      </head>
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
