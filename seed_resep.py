from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Item, Kategori

KATEGORI = [
    "Kue tradisional",
    "Lauk-pauk",
    "Sayuran",
    "Camilan",
    "Makanan utama",
    "Makanan pokok",
]

RESEP = [
    ("Bika Ambon", "Kue tradisional", "Ambon", 100, "Sedang"),
    ("Rendang", "Lauk-pauk", "Sumatera Barat", 300, "Sulit"),
    ("Gulai Belacan", "Lauk-pauk", "Riau", 45, "Mudah"),
    ("Karedok", "Sayuran", "Jawa Barat", 15, "Mudah"),
    ("Pempek", "Camilan", "Sumatera Selatan", 90, "Sedang"),
    ("Pendap", "Lauk-pauk", "Bengkulu", 180, "Sulit"),
    ("Seruit", "Lauk-pauk", "Lampung", 60, "Sedang"),
    ("Lumpia", "Camilan", "Jawa Tengah", 60, "Sedang"),
    ("Nasi Gudeg", "Makanan utama", "Yogyakarta", 240, "Sulit"),
    ("Rujak Cingur", "Makanan utama", "Jawa Timur", 60, "Sedang"),
    ("Papeda", "Makanan pokok", "Papua", 30, "Mudah"),
    ("Jagung Bose", "Makanan pokok", "Nusa Tenggara Timur", 120, "Sedang"),
    ("Kalumpe", "Sayuran", "Kalimantan Tengah", 60, "Sedang"),
    ("Lapa-Lapa", "Makanan pokok", "Sulawesi Tenggara", 90, "Sedang"),
    ("Bolu Paranggi", "Kue tradisional", "Sulawesi Barat", 45, "Sedang"),
]

with Session(engine) as db:
    id_kategori = {}
    for nama in KATEGORI:
        kategori = db.scalar(select(Kategori).where(Kategori.nama == nama))
        if kategori is None:
            kategori = Kategori(nama=nama)
            db.add(kategori)
            db.flush()
        id_kategori[nama] = kategori.id

    for judul, nama_kategori, daerah, waktu, kesulitan in RESEP:
        sudah_ada = db.scalar(select(Item).where(Item.judul == judul))
        if sudah_ada is None:
            db.add(Item(
                judul=judul,
                kategori_id=id_kategori[nama_kategori],
                daerah_asal=daerah,
                waktu_masak=waktu,
                tingkat_kesulitan=kesulitan,
            ))
    db.commit()

print("Seed selesai: kategori dan resep dimuat.")