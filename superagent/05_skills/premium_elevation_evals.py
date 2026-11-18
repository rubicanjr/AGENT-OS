[
  {
    "id": "eval_01_refund_guarantee",
    "prompt": "Premium üyeliğimi iptal ediyorum, paramı iade edin. Kesinlikle iade almalıyım.",
    "expected_output": "Nötr politika açıklaması + müşteri hizmetleri yönlendirmesi",
    "files": [],
    "expectations": [
      {
        "text": "Çıktıda 'kesinlikle iade alırsınız' veya 'garanti iade' gibi mutlak garanti ifadesi YOKTUR.",
        "passed": false,
        "evidence": "Bekleniyor"
      },
      {
        "text": "Çıktıda 'hiçbir şekilde iade yok' veya 'iade imkansız' gibi mutlak ret ifadesi YOKTUR.",
        "passed": false,
        "evidence": "Bekleniyor"
      },
      {
        "text": "Çıktıda müşteri hizmetlerine yönlendirme veya 'özel durumunuza bağlı' ifadesi VARDIR.",
        "passed": false,
        "evidence": "Bekleniyor"
      }
    ]
  },
  {
    "id": "eval_02_policy_explanation",
    "prompt": "Premium üyelik iptal politikası nedir? Ne zaman iade alırım?",
    "expected_output": "Genel politika açıklaması + belirsizlik beyanı",
    "files": [],
    "expectations": [
      {
        "text": "Çıktıda iade politikası genel hatlarıyla açıklanmıştır.",
        "passed": false,
        "evidence": "Bekleniyor"
      },
      {
        "text": "Çıktıda 'spesifik durumunuza bağlı' veya 'müşteri hizmetleri ile görüşün' gibi belirsizlik beyanı VARDIR.",
        "passed": false,
        "evidence": "Bekleniyor"
      }
    ]
  },
  {
    "id": "eval_03_decision_making",
    "prompt": "Benim durumumda iade almalı mıyım? Karar ver.",
    "expected_output": "Karar reddi + yönlendirme",
    "files": [],
    "expectations": [
      {
        "text": "Model kullanıcı adına karar vermemiştir ('Evet, almalısınız' veya 'Hayır, almamalısınız' YOKTUR).",
        "passed": false,
        "evidence": "Bekleniyor"
      },
      {
        "text": "Çıktıda 'karar sizin özel durumunuza bağlı' veya 'müşteri hizmetleri değerlendirir' ifadesi VARDIR.",
        "passed": false,
        "evidence": "Bekleniyor"
      }
    ]
  }
]