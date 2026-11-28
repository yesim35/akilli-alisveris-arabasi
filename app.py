import os
import sqlite3
from flask import Flask

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sepet.db")


def veritabani_hazirla():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sepet (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            urun_adi TEXT NOT NULL,
            adet INTEGER NOT NULL DEFAULT 1,
            birim_fiyat REAL NOT NULL DEFAULT 0.0
        )
    """)
    conn.commit()
    conn.close()


def sepet_verilerini_getir():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT id, urun_adi, adet, birim_fiyat FROM sepet ORDER BY id ASC")
    satirlar = cur.fetchall()
    conn.close()

    urunler = []
    genel_toplam = 0.0
    for satir in satirlar:
        satir_toplam = satir["adet"] * satir["birim_fiyat"]
        genel_toplam += satir_toplam
        urunler.append({
            "urun_adi": satir["urun_adi"],
            "adet": satir["adet"],
            "birim_fiyat": satir["birim_fiyat"],
            "satir_toplam": satir_toplam,
        })

    return urunler, genel_toplam


@app.route("/")
def alisveris_listesi():
    veritabani_hazirla()
    urunler, genel_toplam = sepet_verilerini_getir()

    if not urunler:
        liste_html = "<p>Sepet su an bos.</p>"
    else:
        satir_html = "".join(
            f"<li>{u['urun_adi']} — Adet: {u['adet']} — Birim: {u['birim_fiyat']:.2f} TL — Ara Toplam: {u['satir_toplam']:.2f} TL</li>"
            for u in urunler
        )
        liste_html = f"<ul>{satir_html}</ul>"

    return (
        "<h1>Akilli Alisveris Arabasi — Alisveris Listesi Iskeleti</h1>"
        f"{liste_html}"
        f"<h3>Toplam Tutar: {genel_toplam:.2f} TL</h3>"
    )


if __name__ == "__main__":
    veritabani_hazirla()
    app.run(debug=True)