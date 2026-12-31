import os
import pandas as pd
import matplotlib

# Web sunucusunda ekran penceresi açılmadan grafik çizmek için (pyplot'tan ÖNCE!)
matplotlib.use("Agg") #çizim motoru(Agg)
import matplotlib.pyplot as plt

# Türkçe karakterlerin (ş, ğ, ı, ö, ü, ç) grafikte bozulmaması için
plt.rcParams["font.family"] = "Dejavu Sans"

# Bu aracın CSV dosyasında mutlaka görmek istediği sütun kümesi (set)
GEREKLI_SUTUNLAR = {
    "siparis_no",
    "tarih",
    "urun",
    "kategori",
    "adet",
    "birim_fiyat",
    "sehir",
}


def rapor_uret(csv_yolu, cikti_klasoru="cikti"):
    """
    Verilen CSV dosyasını temizler, 2 PNG grafik ve çok sayfalı Excel üretir.
    Sonuç bilgilerini sözlük (dict) olarak döndürür.
    """
    # Çıktı klasörü yoksa oluştur (varsa hata verme)
    os.makedirs(cikti_klasoru, exist_ok=True)

    # 1. CSV'yi oku
    df = pd.read_csv(csv_yolu)

    # 2. Sütun doğrulaması (küme farkı: gerekli olanlar - dosyada olanlar)
    eksik_sutunlar = GEREKLI_SUTUNLAR - set(df.columns)
    if eksik_sutunlar:
        # sorted(eksik_sutunlar) listesini virgülle birleştirip anlaşılır mesaj fırlat
        eksik_metin = ", ".join(sorted(eksik_sutunlar))
        raise ValueError(f"CSV dosyasında eksik sütunlar var: {eksik_metin}")

    # 3. Tekrar eden sipariş kayıtlarını sil (silinen sayıyı hesapla)
    onceki_satir = len(df)
    df = df.drop_duplicates(subset=["siparis_no"])
    silinen_kopya = onceki_satir - len(df)

    # 4. Sadece 'adet' veya 'birim_fiyat' boş olanları eksik say (sehir boşsa silmeyeceğiz!)
    eksik_mask = df[["adet", "birim_fiyat"]].isna().any(axis=1)
    eksik_df = df[eksik_mask].copy().reset_index(drop=True)
    temiz_df = df[~eksik_mask].copy().reset_index(drop=True)

    # 5. Boş şehirleri "Bilinmiyor" ile doldur (büyük B!) ve ciro sütununu hesapla
    temiz_df["sehir"] = temiz_df["sehir"].fillna("Bilinmiyor")
    temiz_df["ciro"] = temiz_df["adet"] * temiz_df["birim_fiyat"]

    # 6. Özet tablolar (büyükten küçüğe sırala)
    kategori_ozeti = (
        temiz_df.groupby("kategori")["ciro"]
        .sum()
        .sort_values(ascending=False)
    )
    sehir_ozeti = (
        temiz_df.groupby("sehir")["ciro"]
        .sum()
        .sort_values(ascending=False)
    )

    # 7. Çıktı dosya yolları (os.path.join Windows/Linux uyumlu yol birleştirir)
    excel_yolu = os.path.join(cikti_klasoru, "satis_raporu.xlsx")
    kategori_png = os.path.join(cikti_klasoru, "kategori_ciro.png")
    sehir_png = os.path.join(cikti_klasoru, "sehir_ciro.png")

    # 8. Grafik 1 — Kategoriye göre ciro
    fig, ax = plt.subplots(figsize=(7, 4))
    kategori_ozeti.plot(kind="bar", ax=ax, color="#2E86AB")
    ax.set_title("Kategoriye Göre Toplam Ciro")
    ax.set_ylabel("Ciro (TL)")
    ax.tick_params(axis="x", rotation=0)
    plt.tight_layout()
    fig.savefig(kategori_png, dpi=150)
    plt.close(fig)  # Tuvali kapat ki sonraki raporla karışmasın

    # 9. Grafik 2 — Şehre göre ciro
    fig, ax = plt.subplots(figsize=(7, 4))
    sehir_ozeti.plot(kind="bar", ax=ax, color="#F18F01")
    ax.set_title("Şehre Göre Toplam Ciro")
    ax.set_ylabel("Ciro (TL)")
    ax.tick_params(axis="x", rotation=0)
    plt.tight_layout()
    fig.savefig(sehir_png, dpi=150)
    plt.close()

    # 10. Çok sayfalı Excel çıktısı (PermissionError kontrolü ile)
    try:
        with pd.ExcelWriter(excel_yolu, engine="openpyxl") as writer:
            temiz_df.to_excel(writer, sheet_name="Temiz_Veri", index=False)
            kategori_ozeti.to_excel(writer, sheet_name="Kategori_Ozeti", index=True)
            sehir_ozeti.to_excel(writer, sheet_name="Sehir_Ozeti", index=True)
            eksik_df.to_excel(writer, sheet_name="Eksik_Kayitlar", index=False)
    except PermissionError:
        raise PermissionError(
            "satis_raporu.xlsx şu an başka bir programda (Excel gibi) açık. "
            "Lütfen dosyayı kapatıp tekrar deneyin."
        )

    # 11. app.py'nin (ve terminal testinin) kullanacağı özet paketi döndür
    return {
        "excel_yolu": excel_yolu,
        "kategori_grafik": kategori_png,
        "sehir_grafik": sehir_png,
        "toplam_ciro": float(temiz_df["ciro"].sum()),
        "temiz_satir": len(temiz_df),
        "eksik_satir": len(eksik_df),
        "silinen_kopya": silinen_kopya,
    }


# Bu kilit: Sadece bu dosyayı doğrudan çalıştırdığında test yapar.
# app.py import ettiğinde otomatik çalışmaz!
if __name__ == "__main__":
    sonuc = rapor_uret("ornek_satislar.csv", "cikti")
    print("Rapor hazır!")
    print("Toplam Ciro:", sonuc["toplam_ciro"])
    print("Temiz satır:", sonuc["temiz_satir"])
    print("Eksik satır:", sonuc["eksik_satir"])
    print("Silinen çift kayıt:", sonuc["silinen_kopya"])