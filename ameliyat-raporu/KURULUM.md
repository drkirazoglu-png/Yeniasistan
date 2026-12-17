# Kurulum (Claude Code)

Kişisel (tüm projelerde):
- macOS/Linux: `unzip ameliyat-raporu-skill.zip -d ~/.claude/skills/`
- Windows: zip'i `%USERPROFILE%\.claude\skills\` içine çıkar (sonuç: `...\.claude\skills\ameliyat-raporu\SKILL.md`).

Yalnız bir proje için: `<proje>/.claude/skills/ameliyat-raporu/` altına çıkar.

Claude Code'u yeniden başlat; `/ameliyat-raporu` yaz ya da doğrudan dikteyi ver, skill otomatik devreye girer.
claude.ai / Desktop için: Ayarlar > Capabilities > Skills > Upload ile aynı zip yüklenebilir.

Gereksinimler (17.12.2026):
- Python 3. Hesaplamalar `scripts/hesap.py` ile yapılır. Öz-test: `python scripts/hesap.py --test`
- Word çıktısı için `pip install python-docx` gerekir (`scripts/word.py`).
