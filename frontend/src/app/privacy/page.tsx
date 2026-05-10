import React from 'react';
import Header from '@/components/Header';

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-white font-sans text-slate-900">
      <Header />
      <main className="max-w-4xl mx-auto py-20 px-8">
        <h1 className="text-4xl font-black mb-10 tracking-tight">KVKK Aydınlatma Metni ve Gizlilik Politikası</h1>
        
        <div className="space-y-8 text-slate-600 leading-relaxed">
          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">1. Veri Sorumlusu</h2>
            <p>
              DataScienceTutor olarak, kişisel verilerinizin güvenliği hususuna azami hassasiyet göstermekteyiz. 6698 sayılı Kişisel Verilerin Korunması Kanunu (“KVKK”) uyarınca, verileriniz aşağıda açıklanan kapsamda işlenebilecektir.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">2. İşlenen Kişisel Verileriniz</h2>
            <p>Platformumuzu kullanırken aşağıdaki verileriniz işlenmektedir:</p>
            <ul className="list-disc ml-6 mt-2 space-y-2">
              <li>Kimlik ve İletişim Bilgileri: E-posta adresi.</li>
              <li>İşlem Güvenliği Bilgileri: IP adresi, giriş kayıtları, tarayıcı bilgileri.</li>
              <li>Eğitim Verileri: Çözülen görevler, kod blokları, yapay zeka ile etkileşim geçmişi.</li>
              <li>Ödeme Bilgileri: Iyzico aracılığıyla gerçekleştirilen işlem referansları (Kredi kartı bilgileriniz tarafımızca tutulmaz).</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">3. Veri İşleme Amaçları</h2>
            <p>Verileriniz şu amaçlarla işlenir:</p>
            <ul className="list-disc ml-6 mt-2 space-y-2">
              <li>Üyelik işlemlerinin gerçekleştirilmesi ve kullanıcı doğrulaması.</li>
              <li>Yapay zeka asistanının size özel geri bildirimler sunabilmesi.</li>
              <li>SaaS hizmet bedelinin tahsil edilmesi ve faturalandırma süreçleri.</li>
              <li>Platformun güvenliğinin sağlanması ve kötüye kullanımın önlenmesi.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">4. Verilerin Aktarılması</h2>
            <p>
              Kişisel verileriniz, yasal yükümlülüklerimizin yerine getirilmesi amacıyla yetkili kamu kurumları ile ve ödeme süreçlerinin yönetilmesi amacıyla Iyzico (İyzi Ödeme ve Elektronik Para Hizmetleri A.Ş.) ile paylaşılmaktadır.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-bold text-slate-900 mb-4">5. Haklarınız</h2>
            <p>
              KVKK’nın 11. maddesi uyarınca; verilerinizin işlenip işlenmediğini öğrenme, işlenmişse bilgi talep etme, verilerin düzeltilmesini veya silinmesini isteme haklarına sahipsiniz. Taleplerinizi <strong>mkemal@datasciencetutor.cloud</strong> adresine iletebilirsiniz.
            </p>
          </section>
        </div>
      </main>
    </div>
  );
}
