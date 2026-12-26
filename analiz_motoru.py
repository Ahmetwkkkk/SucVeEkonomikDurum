"""
Suç ve Sosyoekonomik Analiz Sistemi — Çekirdek Veri ve Analiz Modülü
--------------------------------------------------------------------
Bu modül, Türkiye (81 il) ve İstanbul (39 ilçe) veri setlerini okur,
temizler, birleştirir, 0–100 Gelişmişlik Puanı ile nüfus ağırlıklı
oranları hesaplar ve İstanbul ilçelerini 3 kentsel tipe ayırır.
"""

from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = BASE_DIR / "verisetleri"
MERKEZ_ILCELER = {"Beyoğlu", "Fatih", "Şişli", "Kadıköy"}


def gelismislik_puani_hesapla(gsyh_serisi: pd.Series, egitim_serisi: pd.Series) -> pd.Series:
    """Kişi başı GSYH ve yükseköğretim oranını 0–100 ölçeğine dönüştürüp ortalamasını alır."""
    if len(gsyh_serisi) == 0 or len(egitim_serisi) == 0:
        raise ValueError("Gelişmişlik puanı hesaplamak için boş olmayan seriler gerekir.")
    g_aralik = gsyh_serisi.max() - gsyh_serisi.min()
    e_aralik = egitim_serisi.max() - egitim_serisi.min()
    if g_aralik == 0 or e_aralik == 0:
        raise ValueError("Serilerde tüm değerler aynı olduğu için 0–100 ölçekleme yapılamaz.")

    g_norm = (gsyh_serisi - gsyh_serisi.min()) / g_aralik * 100.0
    e_norm = (egitim_serisi - egitim_serisi.min()) / e_aralik * 100.0
    return ((g_norm + e_norm) / 2.0).round(2)


def ilce_tipi_siniflandir(ilce_adi: str, yogunluk: float) -> str:
    """İstanbul ilçelerini ticaret merkezi, şehir içi yerleşim veya kenar ilçe olarak ayırır."""
    ad = str(ilce_adi).strip()
    if yogunluk < 0:
        raise ValueError("Nüfus yoğunluğu negatif olamaz.")
    if ad in MERKEZ_ILCELER:
        return "Ticaret & Turizm Merkezi"
    if yogunluk < 4000:
        return "Kenar / Seyrek İlçe"
    return "Şehir İçi Yerleşim"


def nufus_agirlikli_oran_hesapla(olay_sayisi: pd.Series, nufus: pd.Series, yil_sayisi: float = 1.0) -> float:
    """Bir grup için toplam olayı toplam nüfusa bölerek 100.000 kişide gerçek oranı döndürür."""
    toplam_nufus = float(nufus.sum())
    if toplam_nufus <= 0:
        raise ValueError("Toplam nüfus sıfırdan büyük olmalıdır.")
    yillik_olay = float(olay_sayisi.sum()) / float(yil_sayisi)
    return round(yillik_olay / toplam_nufus * 100000.0, 2)


def il_verilerini_yukle(data_dir: Path = DEFAULT_DATA_DIR) -> pd.DataFrame:
    """81 il için 2018–2020 toplam hükümlü verisi ile sosyoekonomik verileri birleştirir."""
    h_yol = Path(data_dir) / "hukumlu_2018_2020.csv"
    s_yol = Path(data_dir) / "sosyoekonomik_il_verileri_csv_halinde.csv"

    h = pd.read_csv(h_yol, encoding="utf-8-sig")
    s = pd.read_csv(s_yol, encoding="utf-8-sig")

    ht = h[(h["gosterge"] == "toplam") & (h["plaka"] != 0)].copy()
    agg = ht.groupby(["plaka", "il"], as_index=False).agg(
        toplam_suc=("sayi", "sum"),
        ort_oran=("oran_100bin", "mean"),
        ort_nufus=("nufus", "mean"),
    )

    df = agg.merge(s, left_on="plaka", right_on="Plaka", how="inner")
    df["gsyh"] = df["Kişi başı GSYH 2024 (TL, cari)"]
    df["gsyh_bin"] = (df["gsyh"] / 1000.0).round(2)
    df["egitim"] = df["Mezun payı / bilinen eğitim durumu (%)"]
    df["nufus_2025"] = df["Nüfus 2025 (kişi)"]
    df["gelismislik_puani"] = gelismislik_puani_hesapla(df["gsyh"], df["egitim"])
    df["grup"] = pd.qcut(
        df["gelismislik_puani"],
        q=4,
        labels=["En Düşük", "Orta-Alt", "Orta-Üst", "En Yüksek"],
    )
    return df.sort_values("plaka").reset_index(drop=True)


def ilce_verilerini_yukle(data_dir: Path = DEFAULT_DATA_DIR) -> pd.DataFrame:
    """İstanbul'un 39 ilçesi için 2022 asayiş ve sosyoekonomik verilerini birleştirir."""
    h_yol = Path(data_dir) / "ilce_hukumlu_2022.csv"
    s_yol = Path(data_dir) / "sosyoekonomik_ilce_verileri.csv"

    h = pd.read_csv(h_yol, encoding="utf-8-sig")
    s = pd.read_csv(s_yol, encoding="utf-8-sig")
    h["İlçe"] = h["İlçe"].str.strip()
    s["İlçe"] = s["İlçe"].str.strip()

    df = pd.merge(h, s, on="İlçe", how="inner").rename(columns={
        "İlçe": "ilce",
        "2022 toplam kayıtlı asayiş olayı": "olay",
        "2022 olay / 100.000 kişi": "oran",
        "Nüfus 2022 (kişi)": "nufus",
        "Kara alanı (km²)": "alan",
        "Yoğunluk 2022 (kişi/km²)": "yogunluk",
        "Kişi başı GSYH 2022 (TL)": "gsyh",
    })
    df["gsyh_bin"] = (df["gsyh"] / 1000.0).round(2)
    df["tip"] = df.apply(lambda r: ilce_tipi_siniflandir(r["ilce"], r["yogunluk"]), axis=1)
    return df.sort_values("oran", ascending=False).reset_index(drop=True)


def ozet_istatistikler(data_dir: Path = DEFAULT_DATA_DIR) -> dict:
    """Türkiye ve İstanbul için ana karşılaştırma özetlerini döndürür."""
    df_il = il_verilerini_yukle(data_dir)
    df_ilce = ilce_verilerini_yukle(data_dir)

    zengin_konut = ["Başakşehir", "Bakırköy", "Beşiktaş", "Ataşehir"]
    yogun_konut = ["Pendik", "Küçükçekmece", "Avcılar", "Esenyurt", "Gaziosmanpaşa", "Zeytinburnu"]

    ort_z = float(df_ilce[df_ilce["ilce"].isin(zengin_konut)]["oran"].mean())
    ort_y = float(df_ilce[df_ilce["ilce"].isin(yogun_konut)]["oran"].mean())

    return {
        "il_sayisi": len(df_il),
        "ilce_sayisi": len(df_ilce),
        "tr_il_ortalamasi": round(float(df_il["ort_oran"].mean()), 2),
        "ist_genel_oran": nufus_agirlikli_oran_hesapla(df_ilce["olay"], df_ilce["nufus"]),
        "ist_zengin_konut_ort": round(ort_z, 1),
        "ist_yogun_konut_ort": round(ort_y, 1),
        "ist_konut_kati": round(ort_y / ort_z, 2),
    }


if __name__ == "__main__":
    print(ozet_istatistikler())
