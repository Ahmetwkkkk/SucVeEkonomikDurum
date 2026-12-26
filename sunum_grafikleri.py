"""
Sunumluk Sade Grafikler — Suç ve Sosyoekonomik Durum Projesi
------------------------------------------------------------
Bu script, `verisetleri/` klasöründeki 4 orijinal CSV dosyasını kullanarak
teknik istatistik terimleri içermeyen, sunuma doğrudan konulabilecek
7 adet yüksek çözünürlüklü PNG grafiği `sunum_grafikleri/` klasörüne kaydeder.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "verisetleri"
OUT_DIR = BASE_DIR / "sunum_grafikleri"
OUT_DIR.mkdir(exist_ok=True)

# Modern sunum renk paleti
NAVY = "#0F172A"
SLATE = "#475569"
LIGHT_GRAY = "#E2E8F0"
BG_SOFT = "#F8FAFC"
BLUE = "#2563EB"
SKY = "#3B82F6"
RED = "#DC2626"
CORAL = "#EA580C"
AMBER = "#D97706"
GREEN = "#059669"
TEAL = "#0D9488"


def set_clean_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlecolor": NAVY,
        "axes.labelsize": 11.5,
        "axes.labelcolor": "#1E293B",
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "xtick.color": "#334155",
        "ytick.color": "#334155",
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.75,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
    })


def fmt_tr(val: float, decimals: int = 0) -> str:
    if decimals == 0:
        return f"{val:,.0f}".replace(",", ".")
    return f"{val:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def load_provinces() -> pd.DataFrame:
    h = pd.read_csv(DATA_DIR / "hukumlu_2018_2020.csv", encoding="utf-8-sig")
    s = pd.read_csv(DATA_DIR / "sosyoekonomik_il_verileri_csv_halinde.csv", encoding="utf-8-sig")

    ht = h[(h["gosterge"] == "toplam") & (h["plaka"] != 0)].copy()
    agg = ht.groupby(["plaka", "il"], as_index=False).agg(
        toplam_suc=("sayi", "sum"),
        ort_oran=("oran_100bin", "mean"),
        ort_nufus=("nufus", "mean"),
    )
    df = agg.merge(s, left_on="plaka", right_on="Plaka", how="inner")
    df["gsyh"] = df["Kişi başı GSYH 2024 (TL, cari)"]
    df["gsyh_bin"] = df["gsyh"] / 1000.0
    df["egitim"] = df["Mezun payı / bilinen eğitim durumu (%)"]
    df["nufus_2025"] = df["Nüfus 2025 (kişi)"]

    # Herkesin kolay anlayacağı 0-100 Gelişmişlik Puanı (%50 Gelir + %50 Eğitim)
    g_norm = (df["gsyh"] - df["gsyh"].min()) / (df["gsyh"].max() - df["gsyh"].min()) * 100.0
    e_norm = (df["egitim"] - df["egitim"].min()) / (df["egitim"].max() - df["egitim"].min()) * 100.0
    df["gelismislik_puani"] = (g_norm + e_norm) / 2.0

    df["grup"] = pd.qcut(
        df["gelismislik_puani"],
        q=4,
        labels=["En Düşük\n(21 İl)", "Orta-Alt\n(20 İl)", "Orta-Üst\n(20 İl)", "En Yüksek\n(20 İl)"],
    )
    return df


def load_districts() -> pd.DataFrame:
    h = pd.read_csv(DATA_DIR / "ilce_hukumlu_2022.csv", encoding="utf-8-sig")
    s = pd.read_csv(DATA_DIR / "sosyoekonomik_ilce_verileri.csv", encoding="utf-8-sig")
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
    df["gsyh_bin"] = df["gsyh"] / 1000.0

    # 3 kentsel ilçe tipi
    merkezler = {"Beyoğlu", "Fatih", "Şişli", "Kadıköy"}

    def classify(row) -> str:
        if row["ilce"] in merkezler:
            return "Ticaret & Turizm Merkezi"
        if row["yogunluk"] < 4000:
            return "Kenar / Seyrek İlçe"
        return "Şehir İçi Yerleşim İlçesi"

    df["tip"] = df.apply(classify, axis=1)
    return df


def chart_01_turkiye_gruplar(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    order = ["En Düşük\n(21 İl)", "Orta-Alt\n(20 İl)", "Orta-Üst\n(20 İl)", "En Yüksek\n(20 İl)"]
    colors = ["#94A3B8", "#60A5FA", "#2563EB", "#1E3A8A"]

    grp = df.groupby("grup", observed=False).agg(
        ort_oran=("ort_oran", "mean"),
        ort_gsyh=("gsyh_bin", "mean"),
        ort_eg=("egitim", "mean"),
        top_nufus=("ort_nufus", "sum"),
        top_suc_yillik=("toplam_suc", lambda s: s.sum() / 3.0),
    ).reindex(order)
    grp["nufus_agirlikli"] = grp["top_suc_yillik"] / grp["top_nufus"] * 100000.0

    x = np.arange(len(order))
    w = 0.36
    b1 = ax.bar(x - w / 2, grp["ort_oran"], w, color=colors, edgecolor="white", linewidth=1.2,
                label="İllerin Basit Ortalaması (Her İl Eşit)")
    b2 = ax.bar(x + w / 2, grp["nufus_agirlikli"], w, color="#F97316", alpha=0.88, edgecolor="white", linewidth=1.2,
                label="Nüfusa Göre Gerçek Oran (Büyük Şehir Etkisi Dahil)")

    tr_mean = df["ort_oran"].mean()
    ax.axhline(tr_mean, color=RED, ls="--", lw=1.6, alpha=0.85,
               label=f"81 İl Ortalaması ({fmt_tr(tr_mean)})")

    for bar in b1:
        val = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, val + 7, fmt_tr(val),
                ha="center", va="bottom", fontsize=11, fontweight="bold", color=NAVY)
    for bar in b2:
        val = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, val + 7, fmt_tr(val),
                ha="center", va="bottom", fontsize=11, fontweight="bold", color="#C2410C")

    # Alt bilgi: her grubun ortalama gelir ve eğitimi
    xlabels = [
        f"{lbl}\n(Ort. {fmt_tr(r.ort_gsyh)}B TL | %{r.ort_eg:.1f} üniv.)"
        for lbl, r in zip(order, grp.itertuples())
    ]
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels, fontsize=9.8)
    ax.set_ylim(0, 505)
    ax.set_ylabel("100.000 Kişi Başına Yıllık Hükümlü Sayısı (2018–2020)")
    ax.set_title(
        "Türkiye Geneli (81 İl): Gelişmişlik Gruplarına Göre Suç Oranı\n"
        "Basit il ortalaması yükseliyor; ancak nüfus hesaba katılınca en zengin grup düşüyor!",
        pad=14,
    )
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.5)
    ax.grid(True, axis="y", alpha=0.55)

    # Vurgu kutusu (En Yüksek grup için — dinamik değerlerle)
    v_esit = grp["ort_oran"].iloc[3]
    v_agir = grp["nufus_agirlikli"].iloc[3]
    ax.annotate(
        f"İstanbul, Ankara ve Kocaeli\nnüfus ağırlığıyla bu grubu\n{fmt_tr(v_esit)}'den {fmt_tr(v_agir)}'ye çekiyor!",
        xy=(3 + w / 2, v_agir + 18),
        xytext=(2.18, 438),
        fontsize=9.2,
        fontweight="bold",
        color="#9A3412",
        bbox=dict(boxstyle="round,pad=0.38", fc="#FFF7ED", ec="#FB923C", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#EA580C", lw=1.4, connectionstyle="arc3,rad=-0.12"),
    )

    plt.tight_layout()
    out = OUT_DIR / "01_turkiye_gelismislik_gruplari.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_02_turkiye_en_yuksek_dusuk_metropol(df: pd.DataFrame) -> Path:
    top8 = df.nlargest(8, "ort_oran").copy()
    top8["kat"] = "En Yüksek 8 İl"

    metros = df[df["il"].isin(["İstanbul", "Kocaeli", "Ankara"])].sort_values("ort_oran", ascending=False).copy()
    metros["kat"] = "En Zengin 3 Metropol"

    bot8 = df.nsmallest(8, "ort_oran").sort_values("ort_oran", ascending=False).copy()
    bot8["kat"] = "En Düşük 8 İl"

    comb = pd.concat([top8, metros, bot8], ignore_index=True)
    comb = comb.iloc[::-1].reset_index(drop=True)

    color_map = {
        "En Yüksek 8 İl": "#DC2626",
        "En Zengin 3 Metropol": "#2563EB",
        "En Düşük 8 İl": "#059669",
    }
    colors = [color_map[c] for c in comb["kat"]]

    fig, ax = plt.subplots(figsize=(12.2, 7.6))
    y = np.arange(len(comb))
    bars = ax.barh(y, comb["ort_oran"], color=colors, height=0.68, edgecolor="white", linewidth=0.8)

    tr_mean = df["ort_oran"].mean()
    ax.axvline(tr_mean, color=NAVY, ls="--", lw=1.6, label=f"81 İl Ortalaması ({fmt_tr(tr_mean)})")

    # Ayırıcı ince çizgiler
    ax.axhline(7.5, color="#CBD5E1", ls=":", lw=1.2)
    ax.axhline(10.5, color="#CBD5E1", ls=":", lw=1.2)

    ylabels = [f"{r.il}  (Puan: {r.gelismislik_puani:.0f}/100)" for r in comb.itertuples()]
    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=9.8)

    # Metropol etiketlerini kalın yap
    for tick, kat in zip(ax.get_yticklabels(), comb["kat"]):
        if kat == "En Zengin 3 Metropol":
            tick.set_fontweight("bold")
            tick.set_color("#1D4ED8")

    for bar, val in zip(bars, comb["ort_oran"]):
        ax.text(val + 7, bar.get_y() + bar.get_height() / 2, fmt_tr(val),
                va="center", fontsize=9.5, fontweight="bold", color=NAVY)

    ax.set_xlim(0, 590)
    ax.set_xlabel("100.000 Kişi Başına Yıllık Hükümlü Sayısı (2018–2020)")
    ax.set_title(
        "Türkiye'de En Yüksek 8 İl, En Düşük 8 İl ve En Zengin 3 Büyük Şehir\n"
        "Türkiye'nin en gelişmiş 3 ili (İstanbul, Kocaeli, Ankara) ülke ortalamasının altında!",
        pad=14,
    )

    patches = [
        mpatches.Patch(color="#DC2626", label="Suç Oranı En Yüksek 8 İl"),
        mpatches.Patch(color="#2563EB", label="En Gelişmiş 3 Metropol (Ortalamanın Altında!)"),
        mpatches.Patch(color="#059669", label="Suç Oranı En Düşük 8 İl"),
        plt.Line2D([0], [0], color=NAVY, ls="--", lw=1.6, label=f"81 İl Ortalaması ({fmt_tr(tr_mean)})"),
    ]
    ax.legend(handles=patches, loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.3)
    ax.grid(True, axis="x", alpha=0.5)

    plt.tight_layout()
    out = OUT_DIR / "02_turkiye_en_yuksek_en_dusuk_ve_metropoller.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_03_turkiye_puan_ve_nufus(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(12.4, 7.1))

    sizes = 55 + (np.sqrt(df["nufus_2025"]) / np.sqrt(df["nufus_2025"].max())) * 820
    tr_mean = df["ort_oran"].mean()
    puan_mean = df["gelismislik_puani"].mean()

    ax.axhline(tr_mean, color="#94A3B8", ls="--", lw=1.2)
    ax.axvline(puan_mean, color="#94A3B8", ls="--", lw=1.2)

    metros = {"İstanbul", "Ankara", "Kocaeli"}
    colors = []
    for r in df.itertuples():
        if r.il in metros:
            colors.append("#2563EB")
        elif r.ort_oran >= tr_mean:
            colors.append("#EF4444")
        else:
            colors.append("#10B981")

    ax.scatter(
        df["gelismislik_puani"],
        df["ort_oran"],
        s=sizes,
        c=colors,
        alpha=0.78,
        edgecolors="#0F172A",
        linewidth=0.8,
        zorder=3,
    )

    labels_pos = {
        "Edirne": (14, 8),
        "Aydın": (-52, 8),
        "Antalya": (14, 8),
        "İzmir": (16, 4),
        "Muğla": (14, -14),
        "Kilis": (-46, 6),
        "Adana": (-58, 6),
        "İstanbul": (-74, 24),
        "Ankara": (-58, -24),
        "Kocaeli": (-20, -26),
        "Şanlıurfa": (12, -4),
        "Hakkari": (12, -14),
        "Muş": (-42, -12),
    }
    for il, (dx, dy) in labels_pos.items():
        row = df[df["il"] == il]
        if row.empty:
            continue
        x = row["gelismislik_puani"].values[0]
        y = row["ort_oran"].values[0]
        extra = ""
        if il == "İstanbul":
            extra = " (15,7M)"
        elif il == "Ankara":
            extra = " (5,9M)"
        elif il == "İzmir":
            extra = " (4,5M)"
        ax.annotate(
            f"{il}{extra}",
            xy=(x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=9.0,
            fontweight="bold",
            color="#1D4ED8" if il in metros else NAVY,
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#94A3B8", alpha=0.92),
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.8),
            zorder=5,
        )

    # Sağ alt köşeye büyük şehir açıklama kutusu
    ax.text(
        0.98,
        0.04,
        "Büyük Şehir Etkisi:\nİstanbul + Ankara + Kocaeli = Türkiye nüfusunun %28'i\nÜçü de en yüksek gelişmişlikte ama suç oranları\nülke ortalamasının (315) altında!",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9.3,
        fontweight="bold",
        color="#1E3A8A",
        bbox=dict(boxstyle="round,pad=0.45", fc="#EFF6FF", ec="#60A5FA", lw=1.2),
    )

    ax.text(0.02, 0.96, "Düşük Puan / Yüksek Oran\n(Örn: Kilis, Afyonkarahisar, Gaziantep)",
            transform=ax.transAxes, va="top", fontsize=8.8, color=SLATE,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E2E8F0", alpha=0.9))
    ax.text(0.98, 0.96, "Yüksek Puan / Yüksek Oran\n(Ege, Akdeniz, Trakya: İzmir, Antalya, Muğla, Edirne)",
            transform=ax.transAxes, va="top", ha="right", fontsize=8.8, color=SLATE,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E2E8F0", alpha=0.9))

    ax.set_xlim(-4, 106)
    ax.set_ylim(130, 580)
    ax.set_xlabel("Gelişmişlik Puanı (0 = En Düşük, 100 = En Yüksek  |  Gelir + Üniversite Mezuniyeti)")
    ax.set_ylabel("100.000 Kişide Yıllık Hükümlü Sayısı (2018–2020)")
    ax.set_title(
        "81 İlin Gelişmişlik Puanı ve Suç Oranı Dağılımı (Daire Boyutu = İl Nüfusu)\n"
        "Nüfusun büyük kısmı ortalamanın altındaki dev şehirlerde toplanıyor",
        pad=34,
    )

    patches = [
        mpatches.Patch(color="#EF4444", label="Ortalama Üstü Suç Oranı (>315)"),
        mpatches.Patch(color="#10B981", label="Ortalama Altı Suç Oranı (<315)"),
        mpatches.Patch(color="#2563EB", label="En Zengin 3 Büyük Metropol"),
    ]
    ax.legend(handles=patches, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=3, frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.0)
    ax.grid(True, alpha=0.45)

    plt.tight_layout()
    out = OUT_DIR / "03_turkiye_gelismislik_puani_ve_nufus_etkisi.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_04_istanbul_siralama(df: pd.DataFrame) -> Path:
    top12 = df.nlargest(12, "oran").copy()
    bot12 = df.nsmallest(12, "oran").sort_values("oran", ascending=False).copy()
    comb = pd.concat([top12, bot12], ignore_index=True).iloc[::-1].reset_index(drop=True)

    tip_colors = {
        "Ticaret & Turizm Merkezi": "#DC2626",
        "Şehir İçi Yerleşim İlçesi": "#2563EB",
        "Kenar / Seyrek İlçe": "#059669",
    }
    colors = [tip_colors[t] for t in comb["tip"]]

    fig, ax = plt.subplots(figsize=(12.5, 8.2))
    y = np.arange(len(comb))
    bars = ax.barh(y, comb["oran"], color=colors, height=0.70, edgecolor="white", linewidth=0.7)

    ist_ort = df["olay"].sum() / df["nufus"].sum() * 100000.0
    ax.axvline(ist_ort, color=NAVY, ls="--", lw=1.6,
               label=f"İstanbul Geneli Ortalama ({fmt_tr(ist_ort)})")
    ax.axhline(11.5, color="#94A3B8", ls=":", lw=1.3)

    ylabels = [f"{r.ilce}  ({fmt_tr(r.gsyh_bin)}B TL)" for r in comb.itertuples()]
    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=9.4)

    for bar, val in zip(bars, comb["oran"]):
        ax.text(val + 85, bar.get_y() + bar.get_height() / 2, fmt_tr(val),
                va="center", fontsize=9.0, fontweight="bold", color=NAVY)

    ax.set_xlim(0, 8100)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: fmt_tr(v)))
    ax.set_xlabel("100.000 Kişi Başına Kayıtlı Asayiş Olayı (2022)")
    ax.set_title(
        "İstanbul (2022): Olay Oranı En Yüksek 12 ve En Düşük 12 İlçe\n"
        "Zirvede gündüz nüfusu dev olan ticaret merkezleri, dipte kenar ilçeler ve zengin yerleşimler var",
        pad=14,
    )

    patches = [
        mpatches.Patch(color="#DC2626", label="Ticaret & Turizm Merkezi (Beyoğlu, Fatih, Şişli, Kadıköy)"),
        mpatches.Patch(color="#2563EB", label="Şehir İçi Yoğun Yerleşim İlçesi"),
        mpatches.Patch(color="#059669", label="Kenar / Seyrek İlçe (Silivri, Çekmeköy, Beykoz vb.)"),
        plt.Line2D([0], [0], color=NAVY, ls="--", lw=1.6, label=f"İstanbul Geneli ({fmt_tr(ist_ort)})"),
    ]
    ax.legend(handles=patches, loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.1)
    ax.grid(True, axis="x", alpha=0.5)

    plt.tight_layout()
    out = OUT_DIR / "04_istanbul_en_yuksek_en_dusuk_ilceler.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_05_istanbul_3_tip(df: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 6.2), gridspec_kw={"width_ratios": [0.95, 1.35]})

    order = [
        "Ticaret & Turizm Merkezi",
        "Şehir İçi Yerleşim İlçesi",
        "Kenar / Seyrek İlçe",
    ]
    short_labels = [
        "Ticaret & Turizm\nMerkezleri\n(4 İlçe)",
        "Şehir İçi Yoğun\nYerleşim İlçeleri\n(24 İlçe)",
        "Kenar / Seyrek\nİlçeler\n(11 İlçe)",
    ]
    tip_colors = {
        "Ticaret & Turizm Merkezi": "#DC2626",
        "Şehir İçi Yerleşim İlçesi": "#2563EB",
        "Kenar / Seyrek İlçe": "#059669",
    }

    # Sol: 3 ilçe tipinin nüfus ağırlıklı gerçek olay oranı
    vals = []
    for t in order:
        sub = df[df["tip"] == t]
        vals.append(sub["olay"].sum() / sub["nufus"].sum() * 100000.0)

    bars = axes[0].bar(
        range(3),
        vals,
        color=[tip_colors[t] for t in order],
        width=0.56,
        edgecolor="white",
        linewidth=1.2,
    )
    for bar, val in zip(bars, vals):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 130, fmt_tr(val),
                     ha="center", va="bottom", fontsize=12.5, fontweight="bold", color=NAVY)

    axes[0].set_xticks(range(3))
    axes[0].set_xticklabels(short_labels, fontsize=9.8)
    axes[0].set_ylim(0, 6600)
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: fmt_tr(v)))
    axes[0].set_ylabel("100.000 Kişide Gerçek Asayiş Olayı (Nüfus Ağırlıklı)")
    axes[0].set_title("3 İlçe Tipinin Ortalama Olay Oranı", pad=10)
    axes[0].grid(True, axis="y", alpha=0.5)

    # Sağ: 3 grubun GSYH vs Olay Oranı dağılımı (balon boyutu = nüfus)
    for t in order:
        sub = df[df["tip"] == t]
        sizes = 55 + (sub["nufus"] / df["nufus"].max()) * 450
        axes[1].scatter(
            sub["gsyh_bin"],
            sub["oran"],
            s=sizes,
            color=tip_colors[t],
            alpha=0.80,
            edgecolors="#0F172A",
            linewidth=0.75,
            label=t,
            zorder=3,
        )

    offsets = {
        "Beyoğlu": (12, 6),
        "Fatih": (12, 6),
        "Şişli": (-52, 8),
        "Kadıköy": (12, 6),
        "Esenyurt": (16, 4),
        "Gaziosmanpaşa": (-60, 20),
        "Zeytinburnu": (-8, 28),
        "Beşiktaş": (-58, -16),
        "Bakırköy": (10, -16),
        "Başakşehir": (-62, -16),
        "Silivri": (-36, -16),
        "Beykoz": (14, -14),
    }
    for name, (dx, dy) in offsets.items():
        row = df[df["ilce"] == name]
        if row.empty:
            continue
        axes[1].annotate(
            name,
            xy=(row["gsyh_bin"].values[0], row["oran"].values[0]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.6,
            fontweight="bold",
            color=NAVY,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#CBD5E1", alpha=0.92),
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7),
            zorder=5,
        )

    axes[1].set_ylim(400, 8000)
    axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: fmt_tr(v)))
    axes[1].set_xlabel("Kişi Başı GSYH (2022, Bin TL)")
    axes[1].set_ylabel("100.000 Kişide Asayiş Olayı (2022)")
    axes[1].set_title("39 İlçenin 3 Farklı Gruba Ayrılmış Görünümü", pad=10)
    axes[1].legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.0)
    axes[1].grid(True, alpha=0.45)

    fig.suptitle(
        "İstanbul İlçeleri: Tüm İlçeleri Aynı Kefeye Koymak Neden Yanıltıcı?",
        fontsize=14.5,
        fontweight="bold",
        color=NAVY,
        y=1.01,
    )
    plt.tight_layout()
    out = OUT_DIR / "05_istanbul_3_ilce_tipi.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_06_istanbul_konut_karsilastirma(df: pd.DataFrame) -> Path:
    zengin = ["Başakşehir", "Bakırköy", "Beşiktaş", "Ataşehir"]
    yogun_alt = ["Pendik", "Küçükçekmece", "Avcılar", "Esenyurt", "Gaziosmanpaşa", "Zeytinburnu"]

    sub_z = df[df["ilce"].isin(zengin)].sort_values("oran", ascending=True)
    sub_a = df[df["ilce"].isin(yogun_alt)].sort_values("oran", ascending=True)

    ort_z = sub_z["oran"].mean()
    ort_a = sub_a["oran"].mean()
    kat = ort_a / ort_z

    comb = pd.concat([sub_z.assign(grp="Yüksek Gelirli Yerleşim"), sub_a.assign(grp="Düşük-Orta Gelirli Yoğun Yerleşim")])
    comb = comb.reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(12.6, 6.6))
    y = np.arange(len(comb))
    colors = ["#059669" if g == "Yüksek Gelirli Yerleşim" else "#EA580C" for g in comb["grp"]]

    bars = ax.barh(y, comb["oran"], color=colors, height=0.65, edgecolor="white", linewidth=1.0)
    ax.axhline(len(sub_z) - 0.5, color="#94A3B8", ls="--", lw=1.4)

    ylabels = [f"{r.ilce}  ({fmt_tr(r.gsyh_bin)}B TL)" for r in comb.itertuples()]
    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=10.5, fontweight="bold")

    for bar, val in zip(bars, comb["oran"]):
        ax.text(val + 65, bar.get_y() + bar.get_height() / 2, fmt_tr(val),
                va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    # Sağ tarafa iki grubun ortalamalarını gösteren vurgu kutuları (barlarla hiç çakışmaz)
    ax.text(
        0.98,
        0.24,
        f"Yüksek Gelirli 4 Yerleşim Ortalaması:\n{fmt_tr(ort_z)} olay / 100 bin",
        transform=ax.transAxes,
        ha="right",
        va="center",
        fontsize=10.2,
        fontweight="bold",
        color="#065F46",
        bbox=dict(boxstyle="round,pad=0.45", fc="#ECFDF5", ec="#34D399", lw=1.3),
    )
    ax.text(
        0.98,
        0.60,
        f"Düşük-Orta Gelirli 6 Yoğun Yerleşim Ortalaması:\n{fmt_tr(ort_a)} olay / 100 bin\n(Yaklaşık {kat:.1f} katı!)",
        transform=ax.transAxes,
        ha="right",
        va="center",
        fontsize=10.2,
        fontweight="bold",
        color="#9A3412",
        bbox=dict(boxstyle="round,pad=0.45", fc="#FFF7ED", ec="#FB923C", lw=1.3),
    )

    ax.set_xlim(0, 6100)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: fmt_tr(v)))
    ax.set_xlabel("100.000 Kişi Başına Kayıtlı Asayiş Olayı (2022)")
    ax.set_title(
        "Aynı Kategoride Kıyaslama: Sadece Şehir İçi Yerleşim İlçeleri\n"
        "Ticaret merkezleri ve köy/kenar ilçeler ayrıldığında beklenen fark netleşiyor!",
        pad=14,
    )

    patches = [
        mpatches.Patch(color="#EA580C", label="Düşük-Orta Gelirli Yoğun Yerleşim İlçeleri"),
        mpatches.Patch(color="#059669", label="Yüksek Gelirli Şehir İçi Yerleşim İlçeleri"),
    ]
    ax.legend(handles=patches, loc="lower right", bbox_to_anchor=(0.98, 0.02),
              frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.3)
    ax.grid(True, axis="x", alpha=0.5)

    plt.tight_layout()
    out = OUT_DIR / "06_istanbul_konut_ilceleri_karsilastirma.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_07_ham_sayi_vs_oran(df_il: pd.DataFrame, df_ilce: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(14.8, 6.0))

    # Sol: İstanbul'da Ham Olayda İlk 6 vs 100 Bin Kişide Oranları
    top6_ilce = df_ilce.nlargest(6, "olay").copy()
    y1 = np.arange(len(top6_ilce))
    colors1 = ["#DC2626" if r.ilce in {"Fatih", "Kadıköy"} else "#2563EB" for r in top6_ilce.itertuples()]

    bars1 = axes[0].barh(y1, top6_ilce["olay"], color=colors1, height=0.62, edgecolor="white")
    axes[0].invert_yaxis()
    axes[0].set_yticks(y1)
    axes[0].set_yticklabels(
        [f"{r.ilce}\n(Nüfus: {fmt_tr(r.nufus / 1000)}B)" for r in top6_ilce.itertuples()],
        fontsize=9.5,
        fontweight="bold",
    )
    for bar, r in zip(bars1, top6_ilce.itertuples()):
        axes[0].text(
            r.olay + 450,
            bar.get_y() + bar.get_height() / 2,
            f"{fmt_tr(r.olay)} olay  →  Oran: {fmt_tr(r.oran)}",
            va="center",
            fontsize=9.2,
            fontweight="bold",
            color=NAVY,
        )
    axes[0].set_xlim(0, 52000)
    axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: fmt_tr(v)))
    axes[0].set_xlabel("2022 Toplam Kayıtlı Asayiş Olayı")
    axes[0].set_title(
        "İstanbul: Ham Sayıda Esenyurt 1., Oranda Fatih 2 Katı!\n(Çünkü Esenyurt'un nüfusu 984 bin, Fatih'in 368 bin)",
        pad=10,
    )
    axes[0].grid(True, axis="x", alpha=0.5)

    # Sağ: Türkiye'de Ham Hükümlü Sayısında İlk 6 vs 100 Bin Kişide Oranları
    top6_il = df_il.nlargest(6, "toplam_suc").copy()
    y2 = np.arange(len(top6_il))
    colors2 = ["#2563EB" if r.il in {"İstanbul", "Ankara"} else "#EA580C" for r in top6_il.itertuples()]

    bars2 = axes[1].barh(y2, top6_il["toplam_suc"], color=colors2, height=0.62, edgecolor="white")
    axes[1].invert_yaxis()
    axes[1].set_yticks(y2)
    axes[1].set_yticklabels(
        [f"{r.il}\n(Nüfus: {r.nufus_2025 / 1e6:.1f}M)" for r in top6_il.itertuples()],
        fontsize=9.5,
        fontweight="bold",
    )
    for bar, r in zip(bars2, top6_il.itertuples()):
        axes[1].text(
            r.toplam_suc + 2000,
            bar.get_y() + bar.get_height() / 2,
            f"{fmt_tr(r.toplam_suc)} kişi  →  Oran: {fmt_tr(r.ort_oran)}",
            va="center",
            fontsize=9.2,
            fontweight="bold",
            color=NAVY,
        )
    axes[1].set_xlim(0, 210000)
    axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: fmt_tr(v)))
    axes[1].set_xlabel("3 Yıllık Toplam Hükümlü Sayısı (2018–2020)")
    axes[1].set_title(
        "Türkiye: Ham Sayıda İstanbul 1., Oranda Ortalamanın Altında!\n(İstanbul: 289, Ankara: 243 — Ülke ortalaması: 315)",
        pad=10,
    )
    axes[1].grid(True, axis="x", alpha=0.5)

    fig.suptitle(
        "Neden Sadece Toplam Suç Sayısına Bakamayız? (Nüfus Etkisi)",
        fontsize=14.5,
        fontweight="bold",
        color=NAVY,
        y=1.01,
    )
    plt.tight_layout()
    out = OUT_DIR / "07_ham_sayi_vs_oran_ornek.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def main() -> None:
    set_clean_style()
    df_il = load_provinces()
    df_ilce = load_districts()

    outputs = [
        chart_01_turkiye_gruplar(df_il),
        chart_02_turkiye_en_yuksek_dusuk_metropol(df_il),
        chart_03_turkiye_puan_ve_nufus(df_il),
        chart_04_istanbul_siralama(df_ilce),
        chart_05_istanbul_3_tip(df_ilce),
        chart_06_istanbul_konut_karsilastirma(df_ilce),
        chart_07_ham_sayi_vs_oran(df_il, df_ilce),
    ]
    print("Sunumluk sade grafikler oluşturuldu:")
    for p in outputs:
        print(f" - {p}")


if __name__ == "__main__":
    main()
