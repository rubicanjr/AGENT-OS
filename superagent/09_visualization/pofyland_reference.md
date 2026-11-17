# Pofyland Referans Tasarımı

**Kaynak:** https://github.com/konuksev/Pofyland
**Tarih:** 2026-11-17
**Durum:** FAZ 9 (Visualization/UI) için referans tasarım dokümanı

## Özet

Pofyland, Claude Code/Codex/Antigravity session'larını **denizanası (jellyfish)** olarak görselleştiren bir Mac uygulamasıdır. Her session bir "Pofy" olarak temsil edilir:
- **Yüzüyor** = çalışıyor
- **Camda bekliyor** = izin/cevap bekliyor
- **Dipte** = boşta

## AGENT OS'a Katkıları

### 1. Canlı Durum Gösterimi
- Her agent'ın durumu anlık olarak görünür
- "Hangi agent bekliyor?" sorusunun çözümü
- Bildirim sistemi (Mac + telefon push)

### 2. Telefondan Yönetim
- Tailscale ile güvenli bağlantı (sadece kendi cihazların)
- Telefon push notification
- Uzaktan onay/cevap verme

### 3. Proje Bazlı Organizasyon
- Her proje bir "ada" olarak gösterilir
- Commit'lerle "mercan" büyür (aktivite göstergesi)
- Çoklu session'lar arası çakışma tespiti (kırmızı bond)

### 4. Limit Takibi
- Claude/Codex kullanım oranı gösterimi
- Kota uyarıları
- Token tasarrufu önerileri

### 5. Yerel Sunucu Mimarisi
- `127.0.0.1:7433` (sadece lokal erişim)
- G5 zero-credential prensibiyle uyumlu
- Session summaries asla dışarı çıkmaz

## AGENT OS Entegrasyon Stratejisi

### FAZ 9: Unified Control Plane UI
09_visualization/
├── unified_control_plane_ui.md (ANA SPEC)
│ ├── 4 panel: OFİS / SOHBET / OPS / EĞİTİM
│ ├── Local server (127.0.0.1:7433 benzeri)
│ ├── WebSocket ile canlı durum
│ └── Telegram bridge (kullanıcı tercihi)
├── pofyland_reference.md (BU DOSYA)
├── skydive_reference.md (3D ofis referansı)
└── ajan-ofisi-kur.md (Fatih Demow rehberi)


### Teknoloji Seçimi
- **Frontend:** React + Three.js (3D opsiyonel)
- **Backend:** Node.js (Express veya Fastify)
- **WebSocket:** Socket.io (canlı durum)
- **Mobil:** PWA (Progressive Web App) + Telegram bot

### Tasarım Prensipleri
1. **Önce çalışan sistem, sonra güzel sistem** (Pofyland yaklaşımı)
2. **2D başla, 3D'ye geç** (maliyet ve karmaşıklık yönetimi)
3. **Local-first** (güvenlik ve privacy)
4. **Telegram bridge** (kullanıcının istediği uzaktan yönetim)

## Pofyland'dan Ödünç Alınacak Pattern'ler

| Pattern | AGENT OS Uyarlaması |
|---|---|
| Denizanası metaforu | Her agent bir kart/icon |
| Camda bekleyen | "İzin bekliyor" durumu |
| Mercan büyümesi | Commit/activity göstergesi |
| Kırmızı bond | Dosya çakışma uyarısı |
| Push notification | Telegram mesaj |
| 127.0.0.1 server | Local AGENT OS server |

## Kısıtlamalar

- Pofyland **sadece Mac** için (Swift, macOS 13+)
- AGENT OS **cross-platform** olmalı (Windows/Linux/Mac)
- Pofyland sadece Claude Code/Codex/Antigravity destekler
- AGENT OS **model-agnostic** olmalı (DeepSeek, Qwen, Groq, vb.)

## Sonraki Adımlar

1. FAZ 3'ü %100 kapat (3-8, 3-9)
2. FAZ 9 brief'ini hazırla (Pofyland + Skydive + ajan-ofisi-kur.md referanslarıyla)
3. `unified_control_plane_ui.md` dosyasını üret
4. Prototip: 2D panel (React + WebSocket)
5. İsteğe bağlı: 3D ofis görünümü (Three.js)

---

**Not:** Bu dosya sadece referans tasarım dokümanıdır. Kod veya implementasyon içermez.