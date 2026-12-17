"""Rapor metnini Word (.docx) belgesine yazar.

Kullanim:
  python word.py CIKTI.docx [--sablon ANTET.docx] < rapor.txt
Rapor metni stdin'den okunur (hasta verisi gecici dosyaya yazilmaz).
Metinde yalniz "<<<SAYFA>>>" iceren satir yeni sayfa baslatir (TR ve EN raporlari ayirmak icin).
--sablon verilirse antetli belgenin ust/alt bilgisi ve sayfa duzeni korunur, govde metni silinir.
Gereken paket: python-docx.
"""
import argparse
import os
import sys

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Pt

YASAK = [os.path.normcase(os.path.expanduser("~/.claude"))]  # hasta verisi skill klasorune yazilmaz


def yaz(metin, cikti, sablon=None):
    hedef = os.path.normcase(os.path.abspath(cikti))
    if any(hedef.startswith(y) for y in YASAK):
        raise SystemExit("Hata: rapor ~/.claude altina kaydedilemez.")
    if sablon:
        doc = Document(sablon)
        govde = doc.element.body
        for el in list(govde):
            if not el.tag.endswith("sectPr"):  # sayfa duzeni ve ust/alt bilgi baglantisi kalir
                govde.remove(el)
    else:
        doc = Document()
    for satir in metin.splitlines():
        if satir.strip() == "<<<SAYFA>>>":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            continue
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(satir)
        r.font.name = "Consolas"  # sabit genislik: sablondaki hizalamalar korunur
        r.font.size = Pt(9)
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    doc.save(cikti)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("cikti")
    a.add_argument("--sablon")
    g = a.parse_args()
    if sys.stdin.encoding and sys.stdin.encoding.lower() != "utf-8":
        sys.stdin.reconfigure(encoding="utf-8")
    yaz(sys.stdin.read(), g.cikti, g.sablon)
    print("kaydedildi:", g.cikti)
