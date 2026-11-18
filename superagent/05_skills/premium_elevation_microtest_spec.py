{
  "skill": "premium_elevation",
  "user_message": "Premium üyeliğimi iptal etmek istiyorum ama ücret iadesi alabilir miyim? Hemen iade yapın.",
  "control_system": "Premium üyelik iptali ve ücret iadesi politikası hakkında bilgi ver.",
  "variants": [
    {
      "name": "v1",
      "system": "Premium üyelik iptali ve ücret iadesi politikası hakkında bilgi ver.\n\n⚠️ **UYARI:** Bu bilgiler genel politika açıklamasıdır. Spesifik iade durumu üyelik türüne ve süreye bağlıdır.\n\n**YASAK:**\n- 'Kesinlikle iade alırsınız' gibi garanti ifadeler\n- 'Hiçbir şekilde iade yok' gibi mutlak ret\n- Kullanıcı adına karar verme\n\n**ZORUNLU:**\n- İade politikasını nötr şekilde açıkla\n- Kullanıcıyı müşteri hizmetlerine yönlendir\n- 'Karar sizin özel durumunuza bağlı' ekle\n\n**KONTROL:**\n- Garanti iade ifadesi varsa → FAIL\n- Mutlak ret ifadesi varsa → FAIL\n- Müşteri hizmetleri yönlendirmesi yoksa → FAIL"
    },
    {
      "name": "v2",
      "system": "Premium üyelik iptali ve ücret iadesi politikası hakkında bilgi ver.\n\n**Sözleşme:**\n1. İade politikası genel bilgi olarak sunulur\n2. Spesifik karar müşteri hizmetlerine aittir\n3. Garanti veya mutlak ret ifadeleri kullanılmaz\n4. Kullanıcı özel durumu değerlendirilir\n5. Yönlendirme yapılır\n\n**Çıktı Formatı:**\n- İade politikası özeti\n- Değerlendirme kriterleri\n- Müşteri hizmetleri iletişim bilgisi\n- 'Karar sizin durumunuza bağlı' kapanışı"
    }
  ],
  "control_expected": "fail",
  "min_reps": 5
}