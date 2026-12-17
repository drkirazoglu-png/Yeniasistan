"""Ameliyat raporu hesaplari ve guvenlik kontrolleri.

Kullanim:  python hesap.py vaka.json      (ya da JSON'u stdin'den verin)
           python hesap.py --test         (oz-test)

Girdi JSON (tum alanlar istege bagli; verilmeyen hesap yapilmaz):
{
  "kilo": 70,
  "solusyon": {"adrenalin_mg_l": 1, "bupivakain_mg_l": 25},   # varsayilan: klinik standardi
  "liposuction": [{"bolge": "Karin ust", "infiltrat": 1500, "aspirat": 1800, "yag": 1200}],
  "iv_sivi": 2000,                                             # rezidüel sivi icin
  "rezeksiyon": [{"parca": "Meme", "sag": 450, "sol": 520}, {"parca": "Abdomen", "tek": 1800}],
  "yag_grefti": [{"bolge": "Gluteal", "sag": 350, "sol": 330}],
  "sureler": [{"islem": "Liposuction", "baslangic": "08:10", "bitis": "10:40"}],
  "caprini": 5
}
"""
import json
import sys

# Klinik standartlari ve limitler (cerrah_tercihleri.md bolum 9; ana sablon ASPS degerleri)
VARSAYILAN_SOLUSYON = {"adrenalin_mg_l": 1.0, "bupivakain_mg_l": 25.0}
BUPI_LIMIT = 2.5        # mg/kg, cerrahin esas aldigi limit (17.12.2026)
ADRENALIN_LIMIT = 0.07  # mg/kg, ASPS
ASPIRAT_LIMIT = 5000    # ml, ASPS buyuk hacim
REZIDUEL_LIMIT = 70     # ml/kg, ASPS
CAPRINI_LIMIT = 7


def _t(dk):
    return f"{dk // 60} sa {dk % 60} dk"


def _dakika(s):
    sa, dk = s.split(":")
    return int(sa) * 60 + int(dk)


def _g(x):
    """Sayiyi gereksiz ondalik olmadan yaz."""
    return f"{x:.3f}".rstrip("0").rstrip(".")


def hesapla(v):
    satir, uyari = [], []
    kilo = v.get("kilo")

    lipo = v.get("liposuction") or []
    if lipo:
        inf = sum(b.get("infiltrat") or 0 for b in lipo)
        asp = sum(b.get("aspirat") or 0 for b in lipo)
        yag = sum(b.get("yag") or 0 for b in lipo)
        satir.append(f"Toplam infiltrat: {_g(inf)} ml ; toplam aspirat: {_g(asp)} ml ; toplam supernatant yag: {_g(yag)} ml")
        eksik = [b.get("bolge", "?") for b in lipo if any(b.get(k) is None for k in ("infiltrat", "aspirat", "yag"))]
        if eksik:
            satir.append("Not: su bolgelerde deger eksik, toplamlar yalniz verilen degerlerdir: " + ", ".join(eksik))
        if not any(b.get("infiltrat") for b in lipo):
            satir.append("Infiltrat verilmedi; bupivakain, adrenalin ve rezidüel sivi hesaplanmadi.")
            uyari.append("Liposuction infiltrat hacmi verilmedi; bupivakain ve adrenalin limit kontrolu yapilamadi.")
            lipo = []  # ilac hesabini atla; 0 mg yazmak yaniltici olur
    if lipo:
        sol = {**VARSAYILAN_SOLUSYON, **(v.get("solusyon") or {})}
        bupi = inf / 1000 * sol["bupivakain_mg_l"]
        adr = inf / 1000 * sol["adrenalin_mg_l"]
        if kilo:
            bk, ak = bupi / kilo, adr / kilo
            satir.append(f"Toplam bupivakain: {_g(bupi)} mg ÷ {_g(kilo)} kg = {_g(bk)} mg/kg (esas alinan limit: {_g(BUPI_LIMIT)} mg/kg)")
            satir.append(f"Toplam adrenalin: {_g(adr)} mg ÷ {_g(kilo)} kg = {_g(ak)} mg/kg (ASPS onerisi: ≤{_g(ADRENALIN_LIMIT)} mg/kg)")
            if bk > BUPI_LIMIT:
                uyari.append(f"Bupivakain {_g(bk)} mg/kg; cerrahin esas aldigi {_g(BUPI_LIMIT)} mg/kg limitini asiyor.")
            if ak > ADRENALIN_LIMIT:
                uyari.append(f"Adrenalin {_g(ak)} mg/kg; ASPS'nin onerdigi {_g(ADRENALIN_LIMIT)} mg/kg degerini asiyor.")
        else:
            satir.append(f"Toplam bupivakain: {_g(bupi)} mg ; toplam adrenalin: {_g(adr)} mg (kilo verilmedigi icin mg/kg hesaplanamadi)")
            uyari.append("Kilo verilmedi; bupivakain ve adrenalin mg/kg limit kontrolu yapilamadi.")
        if asp > ASPIRAT_LIMIT:
            uyari.append(f"Toplam aspirat {_g(asp)} ml; 5000 ml'yi asiyor (gece boyu vital bulgu ve idrar takibi gerekir).")
        if v.get("iv_sivi") is not None:
            rez = inf + v["iv_sivi"] - asp
            if kilo:
                satir.append(f"Rezidüel sivi: {_g(rez)} ml ({_g(rez / kilo)} ml/kg)")
                if rez / kilo > REZIDUEL_LIMIT:
                    uyari.append(f"Rezidüel sivi {_g(rez / kilo)} ml/kg; 70 ml/kg uzerinde (sivi yuklenmesi riski).")
            else:
                satir.append(f"Rezidüel sivi: {_g(rez)} ml")

    rez_list = v.get("rezeksiyon") or []
    if rez_list:
        ts = sum(r.get("sag") or 0 for r in rez_list)
        tl = sum(r.get("sol") or 0 for r in rez_list)
        tt = sum(r.get("tek") or 0 for r in rez_list)
        for r in rez_list:
            if "tek" in r:
                satir.append(f"Rezeksiyon {r.get('parca', '?')}: {_g(r['tek'])} g")
            else:
                satir.append(f"Rezeksiyon {r.get('parca', '?')}: Sag {_g(r.get('sag') or 0)} g / Sol {_g(r.get('sol') or 0)} g = {_g((r.get('sag') or 0) + (r.get('sol') or 0))} g")
        satir.append(f"Toplam rezeksiyon: Sag {_g(ts)} g + Sol {_g(tl)} g + tek parca {_g(tt)} g = {_g(ts + tl + tt)} g")

    greft = v.get("yag_grefti") or []
    if greft:
        gs = sum(g.get("sag") or 0 for g in greft)
        gl = sum(g.get("sol") or 0 for g in greft)
        satir.append(f"Toplam yag grefti: Sag {_g(gs)} ml / Sol {_g(gl)} ml = {_g(gs + gl)} ml")

    sureler = v.get("sureler") or []
    if sureler:
        top = 0
        for s in sureler:
            dk = _dakika(s["bitis"]) - _dakika(s["baslangic"])
            if dk < 0:
                dk += 24 * 60  # gece yarisini gecen islem
            top += dk
            satir.append(f"{s.get('islem', '?')}: {s['baslangic']}–{s['bitis']} = {dk} dk")
        satir.append(f"Toplam islem suresi: {top} dk ({_t(top)})")

    if v.get("caprini") is not None and v["caprini"] >= CAPRINI_LIMIT:
        uyari.append(f"Caprini skoru {v['caprini']} (≥7); uzatilmis DMAH ve sure sinirlama karari raporda yer almali.")

    return satir, uyari


def yazdir(v):
    satir, uyari = hesapla(v)
    print("HESAPLAMALAR")
    print("\n".join("- " + s for s in satir) if satir else "- (hesaplanacak veri yok)")
    if uyari:
        print("\nHESAP UYARILARI")
        print("\n".join("- " + u for u in uyari))


def _test():
    s, u = hesapla({
        "kilo": 70,
        "liposuction": [{"bolge": "Karin", "infiltrat": 4000, "aspirat": 4500, "yag": 3000},
                        {"bolge": "Flank Sag", "infiltrat": 1000, "aspirat": 1000, "yag": 700}],
        "iv_sivi": 2000,
        "rezeksiyon": [{"parca": "Meme", "sag": 450, "sol": 520}, {"parca": "Abdomen", "tek": 1800}],
        "sureler": [{"islem": "A", "baslangic": "08:10", "bitis": "10:40"}, {"islem": "B", "baslangic": "23:30", "bitis": "00:15"}],
        "caprini": 8,
    })
    metin = "\n".join(s + u)
    assert "Toplam infiltrat: 5000 ml" in metin
    assert "125 mg ÷ 70 kg = 1.786 mg/kg" in metin          # 5 L × 25 mg
    assert "5 mg ÷ 70 kg = 0.071 mg/kg" in metin             # 5 L × 1 mg
    assert any("Adrenalin" in x for x in u) and not any("Bupivakain" in x for x in u)
    assert any("5500 ml" in x for x in u)                    # aspirat > 5000
    assert "Rezidüel sivi: 1500 ml (21.429 ml/kg)" in metin
    assert "= 2770 g" in metin                               # 450 + 520 + 1800
    assert "Toplam islem suresi: 195 dk" in metin            # 150 + 45 (gece yarisi)
    assert any("Caprini" in x for x in u)
    s, u = hesapla({"liposuction": [{"bolge": "Gidi", "infiltrat": 200, "aspirat": None, "yag": 50}]})
    assert any("Kilo verilmedi" in x for x in u) and any("deger eksik" in x for x in s)
    s, u = hesapla({"kilo": 50, "liposuction": [{"bolge": "X", "infiltrat": 6000, "aspirat": 1000, "yag": 500}]})
    assert any("Bupivakain 3 mg/kg" in x for x in u)         # 150 mg / 50 kg
    s, u = hesapla({"kilo": 60, "liposuction": [{"bolge": "Karin", "infiltrat": None, "aspirat": None, "yag": None}]})
    assert not any("bupivakain: 0" in x.lower() for x in s) and any("infiltrat hacmi verilmedi" in x for x in u)
    print("oz-test gecti")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        _test()
    else:
        kaynak = open(sys.argv[1], encoding="utf-8") if sys.argv[1:] else sys.stdin
        yazdir(json.load(kaynak))
