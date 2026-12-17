# Yeniasistan – ameliyat raporu skill

Plastik, rekonstrüktif ve estetik cerrahi için ameliyat raporu asistanı: Claude Code skill'i.
Cerrahın dikte/notunu kliniğin şablonlarına işleyip medikolegal açıdan eksiksiz ameliyat raporu üretir.

- `ameliyat-raporu/SKILL.md`: rol, kesin kurallar, çıktı formatı, gizlilik ve sınırlar
- `ameliyat-raporu/references/Estetik_cerrahi_ameliyat_raporlari.md`: işlem şablonları ve ortak veri blokları
- `ameliyat-raporu/references/rapor_iskeleti.txt`: rapor iskeleti
- `ameliyat-raporu/references/cerrah_tercihleri.md`: cerrah tercihleri (şablonla çelişirse geçerli olan)
- `ameliyat-raporu/references/dikte-sozlugu-tr-en.csv`: dikte sözlüğü

Bu depoda hasta verisi yoktur ve olmamalıdır.

## Kurulum
`ameliyat-raporu/` klasörünü `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`) altına kopyala, Claude Code'u yeniden başlat.
