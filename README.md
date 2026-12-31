# Otomatik Satış Raporlayıcı (P2)

Ham satış CSV dosyalarını tek tıkla temizleyen, özet ciro grafikleri üreten ve çok sayfalı Excel (`.xlsx`) raporu oluşturan sade bir FastAPI web aracı.

![Otomatik Satış Raporlayıcı Demo](demo.png)

## Özellikler

- **Veri doğrulama:** Beklenen 7 sütunun (`siparis_no`, `tarih`, `urun`, `kategori`, `adet`, `birim_fiyat`, `sehir`) eksik olup olmadığını kontrol eder.
- **Otomatik temizlik:** Tekrar eden `siparis_no` kayıtlarını siler; `adet` veya `birim_fiyat` değeri boş olan satırları ayrı sekmeye taşır; boş şehirleri `Bilinmiyor` olarak etiketler.
- **Çok sayfalı Excel raporu:** `Temiz_Veri`, `Kategori_Ozeti`, `Sehir_Ozeti` ve `Eksik_Kayitlar` sekmelerinden oluşan `satis_raporu.xlsx` çıktısı üretir.
- **Grafik önizleme:** Kategori ve şehir bazlı toplam ciro grafiklerini (`.png`, Türkçe karakter destekli) doğrudan arayüzde gösterir.
- **İzole ve güvenli yapı:** Her yükleme benzersiz `rapor_id` alt klasöründe işlenir; dosya indirme ucu izin verilen çıktı dosyalarıyla sınırlandırılmıştır.
- **API anahtarsız ve ücretsiz:** Harici servis veya `.env` gerektirmez, tamamen yerel çalışır.

## Proje Yapısı

```text
p2-otomatik-raporlayici/
├── rapor_motoru.py      # Veri temizleme, grafik ve Excel üretim motoru
├── app.py               # FastAPI sunucusu ve dosya indirme uç noktaları
├── static/
│   └── index.html       # Sade CSV yükleme ve önizleme arayüzü
├── ornek_satislar.csv   # Deneme için örnek ham satış verisi
├── demo.png             # Uygulama ekran görüntüsü
├── requirements.txt     # Python bağımlılıkları
└── .gitignore