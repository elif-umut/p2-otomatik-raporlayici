import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from rapor_motoru import rapor_uret

app = FastAPI(title="P2 - Otomatik Satış Raporlayıcı")

CIKTI_ANA_KLASOR = "cikti"
os.makedirs(CIKTI_ANA_KLASOR, exist_ok=True)

IZINLI_DOSYALAR = {
    "satis_raporu.xlsx",
    "kategori_ciro.png",
    "sehir_ciro.png",
}

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def ana_sayfa():
    return FileResponse("static/index.html")


@app.post("/api/rapor-olustur")
async def rapor_olustur(dosya: UploadFile = File(...)):
    # Yüklenen dosyanın uzantısı .csv olmalıdır.
    if not dosya.filename or not dosya.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Lütfen sadece .csv uzantılı bir dosya yükleyin.",
        )

    rapor_id = uuid.uuid4().hex[:8]
    rapor_klasoru = os.path.join(CIKTI_ANA_KLASOR, rapor_id)
    os.makedirs(rapor_klasoru, exist_ok=True)

    csv_yolu = os.path.join(rapor_klasoru, "yuklenen.csv")
    icerik = await dosya.read()
    # CSV dosyasını ikili olarak yazmak için dosya açma modu "wb" olmalıdır.
    with open(csv_yolu, "wb") as f:
        f.write(icerik)

    try:
        # rapor_uret fonksiyonuna sırasıyla CSV dosya yolu ve çıktı klasörü verilir.
        sonuc = rapor_uret(csv_yolu,rapor_klasoru)
    except ValueError as hata:
        # Geçersiz veri hataları için HTTP 400 Bad Request kullanılır.
        raise HTTPException(status_code=400, detail=str(hata))
    except PermissionError as hata:
        raise HTTPException(status_code=409, detail=str(hata))

    return {
        "rapor_id": rapor_id,
        "toplam_ciro": sonuc["toplam_ciro"],
        "temiz_satir": sonuc["temiz_satir"],
        "eksik_satir": sonuc["eksik_satir"],
        "silinen_kopya": sonuc["silinen_kopya"],
        "excel_url": f"/api/indir/{rapor_id}/satis_raporu.xlsx",
        "kategori_grafik_url": f"/api/indir/{rapor_id}/kategori_ciro.png",
        "sehir_grafik_url": f"/api/indir/{rapor_id}/sehir_ciro.png",
    }


@app.get("/api/indir/{rapor_id}/{dosya_adi}")
def dosya_indir(rapor_id: str, dosya_adi: str):
    if not rapor_id.isalnum() or dosya_adi not in IZINLI_DOSYALAR:
        raise HTTPException(status_code=404, detail="Geçersiz dosya isteği.")

    dosya_yolu = os.path.join(CIKTI_ANA_KLASOR, rapor_id, dosya_adi)
    if not os.path.exists(CIKTI_ANA_KLASOR):
        raise HTTPException(status_code=404, detail="Dosya bulunamadı.")

    indirilen_ad = dosya_adi if dosya_adi.endswith(".xlsx") else None
    return FileResponse(dosya_yolu, filename=indirilen_ad)