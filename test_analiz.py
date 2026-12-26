"""
Suç ve Sosyoekonomik Analiz Sistemi — PyTest Test Senaryoları (TC-01 .. TC-08)
------------------------------------------------------------------------------
Makalede ve Google Colab defterinde kullanılan 4 temel grafiği ve çekirdek
veri/hesaplama adımlarını doğrular.

Çalıştırmak için proje kök klasöründe:
    pytest -v
"""

import json
from pathlib import Path
import sys
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analiz_motoru import (
    gelismislik_puani_hesapla,
    il_verilerini_yukle,
    ilce_tipi_siniflandir,
    ilce_verilerini_yukle,
    nufus_agirlikli_oran_hesapla,
    ozet_istatistikler,
)


def test_tc01_il_verileri_eksiksiz_yuklenir():
    """TC-01 (Entegrasyon): 81 il kayıpsız yüklenmeli ve kritik sütunlarda eksik değer olmamalı."""
    df_il = il_verilerini_yukle()
    assert len(df_il) == 81
    assert df_il["plaka"].nunique() == 81
    assert df_il[["il", "ort_oran", "gsyh", "egitim", "gelismislik_puani"]].isna().sum().sum() == 0


def test_tc02_ilce_verileri_eksiksiz_birlesir():
    """TC-02 (Entegrasyon): İstanbul'un 39 ilçesi birebir birleşmeli ve iki dosyadaki nüfus tutmalı."""
    df_ilce = ilce_verilerini_yukle()
    assert len(df_ilce) == 39
    assert df_ilce["ilce"].nunique() == 39
    assert (df_ilce["Nüfus 2022"] == df_ilce["nufus"]).all()
    assert df_ilce[["ilce", "olay", "oran", "gsyh", "yogunluk"]].isna().sum().sum() == 0


def test_tc03_nufus_agirlikli_oran_dogru_hesaplanir():
    """TC-03 (Birim): Nüfus ağırlıklı 100.000 kişi başına oran hesabı matematiksel olarak doğru olmalı."""
    olay = pd.Series([1000, 3000])
    nufus = pd.Series([100000, 300000])
    assert nufus_agirlikli_oran_hesapla(olay, nufus) == 1000.0

    df_ilce = ilce_verilerini_yukle()
    ist_oran = nufus_agirlikli_oran_hesapla(df_ilce["olay"], df_ilce["nufus"])
    assert 2590.0 <= ist_oran <= 2600.0


def test_tc04_gelismislik_puani_sinir_degerleri():
    """TC-04 (Sınır Değer): 0–100 Gelişmişlik Puanı tüm illerde [0, 100] aralığında kalmalı."""
    df_il = il_verilerini_yukle()
    assert df_il["gelismislik_puani"].min() >= 0.0
    assert df_il["gelismislik_puani"].max() <= 100.0
    assert df_il.loc[df_il["gelismislik_puani"].idxmax(), "il"] == "Ankara"
    assert df_il.loc[df_il["gelismislik_puani"].idxmin(), "il"] == "Şanlıurfa"


def test_tc05_istanbul_ilce_tipi_siniflandirma():
    """TC-05 (Kara Kutu): 39 İstanbul ilçesi 4 merkez, 24 şehir içi yerleşim ve 11 kenar ilçeye ayrılmalı."""
    df_ilce = ilce_verilerini_yukle()
    dagilim = df_ilce["tip"].value_counts().to_dict()
    assert dagilim["Ticaret & Turizm Merkezi"] == 4
    assert dagilim["Şehir İçi Yerleşim"] == 24
    assert dagilim["Kenar / Seyrek İlçe"] == 11
    assert ilce_tipi_siniflandir("Fatih", 23619.4) == "Ticaret & Turizm Merkezi"
    assert ilce_tipi_siniflandir("Beşiktaş", 9727.4) == "Şehir İçi Yerleşim"
    assert ilce_tipi_siniflandir("Silivri", 249.8) == "Kenar / Seyrek İlçe"


def test_tc06_gecersiz_girdide_hata_verir():
    """TC-06 (Beyaz Kutu): Geçersiz (negatif/sıfır/boş) girdilerde sistem ValueError vermeli."""
    with pytest.raises(ValueError):
        ilce_tipi_siniflandir("Testİlçe", -150.0)

    with pytest.raises(ValueError):
        nufus_agirlikli_oran_hesapla(pd.Series([100]), pd.Series([0]))

    with pytest.raises(ValueError):
        gelismislik_puani_hesapla(pd.Series([], dtype=float), pd.Series([], dtype=float))


def test_tc07_sehir_ici_karsilastirma_ozeti():
    """TC-07 (Sistem): Özet metrikler Türkiye ve İstanbul şehir içi yerleşim farkını doğru üretmeli."""
    ozet = ozet_istatistikler()
    assert ozet["il_sayisi"] == 81
    assert ozet["ilce_sayisi"] == 39
    assert 310.0 <= ozet["tr_il_ortalamasi"] <= 320.0
    assert ozet["ist_yogun_konut_ort"] > ozet["ist_zengin_konut_ort"]
    assert 1.70 <= ozet["ist_konut_kati"] <= 1.85


def test_tc08_makale_grafikleri_ve_colab_defteri_uyumlu():
    """TC-08 (Sistem / Çıktı): Makaledeki 4 ana grafik PNG'si ve 4 grafikli Colab defteri eksiksiz olmalı."""
    grafik_klasoru = ROOT / "sunum_grafikleri"
    makale_grafikleri = [
        "01_turkiye_gelismislik_gruplari.png",
        "02_turkiye_en_yuksek_en_dusuk_ve_metropoller.png",
        "04_istanbul_en_yuksek_en_dusuk_ilceler.png",
        "08_hepsi_vs_sehir_ici_karsilastirma.png",
    ]
    for dosya in makale_grafikleri:
        yol = grafik_klasoru / dosya
        assert yol.exists(), f"Eksik makale grafiği: {dosya}"
        assert yol.stat().st_size > 10_000, f"Grafik dosyası beklenenden küçük: {dosya}"

    colab_yolu = ROOT / "Suc_ve_Sosyoekonomik_Plotly_Colab.ipynb"
    assert colab_yolu.exists(), "Google Colab defteri bulunamadı"
    nb = json.loads(colab_yolu.read_text(encoding="utf-8"))
    kod_hucreleri = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    assert len(kod_hucreleri) == 6
    grafik_hucreleri = [k for k in kod_hucreleri if ".show()" in k]
    assert len(grafik_hucreleri) == 4
