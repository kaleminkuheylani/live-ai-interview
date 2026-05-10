import React from 'react';
import Header from '@/components/Header';

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-white font-sans text-slate-900">
      <Header />
      <main className="max-w-4xl mx-auto py-20 px-8">
        <h1 className="text-4xl font-black mb-10 tracking-tight">Kullanım Şartları ve Koşulları</h1>
        
        <div className="space-y-8 text-slate-600 leading-relaxed">
          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">1. Hizmet Kapsamı</h2>
            <p>
              DataScienceTutor, kullanıcılara yapay zeka destekli veri bilimi eğitimi ve interaktif sandbox ortamı sağlayan bir SaaS platformudur. Hizmetlerin kullanımı, belirli kredi paketlerinin satın alınmasıyla mümkündür.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">2. Üyelik ve Güvenlik</h2>
            <p>
              Kullanıcılar, kayıt sırasında verdikleri bilgilerin doğruluğundan sorumludur. Hesap güvenliği kullanıcıya aittir; şifrenin üçüncü kişilerle paylaşılması sonucu doğacak zararlardan platform sorumlu tutulamaz.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">3. Ödeme ve İade Politikası</h2>
            <ul className="list-disc ml-6 mt-2 space-y-2">
              <li>Ödemeler Iyzico güvenli ödeme altyapısı üzerinden gerçekleştirilir.</li>
              <li>Satın alınan krediler dijital içerik niteliğinde olduğundan, kullanılmaya başlandığı andan itibaren iadesi mümkün değildir.</li>
              <li>Kredilerin kullanım süresi ve paket detayları market sayfasında belirtilen şartlara tabidir.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">4. Fikri Mülkiyet</h2>
            <p>
              Platform üzerindeki tüm içerik, tasarım, yapay zeka algoritmaları ve eğitim materyalleri DataScienceTutor'a aittir. İzinsiz kopyalanması, çoğaltılması veya ticari amaçla kullanılması yasaktır.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">5. Sorumluluk Sınırları</h2>
            <p>
              Yapay zeka tarafından üretilen kodlar ve geri bildirimler tavsiye niteliğindedir. Bu kodların gerçek projelerde kullanımından doğabilecek hatalardan DataScienceTutor sorumlu değildir.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">6. Değişiklik Hakları</h2>
            <p>
              DataScienceTutor, hizmet şartlarını ve fiyatlandırma politikasını önceden bildirimde bulunmaksızın güncelleme hakkını saklı tutar.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">7. İletişim</h2>
            <p>
              Şartlar ve koşullarla ilgili her türlü sorunuz için <strong>mkemal@datasciencetutor.cloud</strong> adresi üzerinden bizimle iletişime geçebilirsiniz.
            </p>
          </section>
        </div>
      </main>
    </div>
  );
}
