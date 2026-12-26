# Suç ve Sosyoekonomik Analiz Sistemi

## Proje Hakkında

Proje, Türkiye'deki sosyoekonomik koşullar ile suç göstergeleri arasındaki ilişkiyi incelemek amacıyla hazırlanmıştır.

Projede TÜİK, Adalet Bakanlığı ve Sanayi ve Teknoloji Bakanlığı gibi kurumlardan elde edilen veriler kullanılarak Türkiye genelinde ve İstanbul ilçelerinde karşılaştırmalı analizler yapılacaktır.

Python kullanılarak verilerin düzenlenmesi, istatistiksel analizlerin gerçekleştirilmesi ve sonuçların grafiklerle görselleştirilmesi yapılacaktır.

Projenin temel amacı, sosyoekonomik koşullar ile suç göstergeleri arasındaki olası ilişkileri veriler üzerinden incelemek ve anlaşılır sonuçlar ortaya koymaktır.

## Kullanılan Kütüphaneler

- **Veri İşleme:** `pandas`, `numpy`, `scipy`
- **Görselleştirme:** `matplotlib`, `seaborn`, `plotly`
- **Yazılım Testi:** `pytest`

## Kurulum ve Çalıştırma Talimatları

### 1. Ortamı ve Kütüphaneleri Kurma
```bash
git clone https://github.com/Ahmetwkkkk/SucVeEkonomikDurum.git
cd SucVeEkonomikDurum
pip install -r requirements.txt
```

### 2. Analiz Özetini ve Grafikleri Çalıştırma
```bash
python3 analiz_motoru.py
python3 sunum_grafikleri.py
```

### 3. Yazılım Testlerini (`PyTest`) Çalıştırma
```bash
python -m pytest -v
```

### 4. Google Colab Üzerinde Çalıştırma
`Suc_ve_Sosyoekonomik_Plotly_Colab.ipynb` dosyasını [Google Colab](https://colab.research.google.com) üzerinde açıp **Çalışma Zamanı → Tümünü Çalıştır** seçeneğini tıklamanız yeterlidir. Defter, CSV veri setlerini otomatik olarak GitHub deposundan çeker ve makaledeki 4 etkileşimli grafiği oluşturur.

## Örnek Çıktılar ve Temel Bulgular

- **Türkiye Geneli (81 İl):** İller eşit ağırlıkla gruplandığında düşük gelişmişlik grubunda 100.000 kişide 249 olan hükümlü oranı en yüksek grupta 371'e çıkmaktadır. Ancak ülke nüfusunun %28'ini barındıran en gelişmiş 3 il (**İstanbul: 289, Kocaeli: 262, Ankara: 243**) ülke ortalamasının (315) altında kalmakta ve nüfus ağırlığıyla en yüksek grubu 337'ye çekmektedir.
- **İstanbul İlçeleri (39 İlçe, 2022):** Tüm ilçelere tek seferde bakıldığında gündüz nüfusu yoğun ticaret merkezleri (**Beyoğlu: 7.140, Fatih: 6.659, Şişli: 5.960, Kadıköy: 3.986**) zirvede yer almaktadır. Ticaret merkezleri ve seyrek kenar ilçeler (Silivri, Çekmeköy, Beykoz vb.) ayrılıp yalnızca şehir içi yerleşim ilçeleri kıyaslandığında, düşük-orta gelirli yoğun yerleşimlerde olay ortalaması (**3.149**) yüksek gelirli yerleşimlerin (**1.766**) yaklaşık **1,8 katına** çıkmaktadır.

Örnek grafik çıktıları `sunum_grafikleri/` klasöründe, gerçek `PyTest` çalıştırma çıktısı ise `tests/pytest_sonuc.png` dosyasında yer almaktadır.

## UML Diyagramları

### 1. Use Case Diyagramı
Sistemin kullanıcıya sunduğu temel işlemleri ve kullanıcı ile sistem arasındaki etkileşimi gösterir. Veri toplama, analiz yapma ve rapor oluşturma gibi işlemleri içerir.

### 2. Activity Diyagramı
Projenin çalışma sürecini adım adım açıklar. Verilerin toplanması ve temizlenmesiyle başlayan süreç, analizlerin yapılması ve sonuçların raporlanmasıyla tamamlanır.

### 3. Class Diyagramı
Sistemdeki sınıfları, özelliklerini ve görevlerini gösterir. Ayrıca veri kaynakları, analiz işlemleri ve raporlama bölümleri arasındaki ilişkileri açıklar.
