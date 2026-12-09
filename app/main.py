from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Item, Kategori, Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])


class MatkulIn(BaseModel):
    kode: str
    nama: str
    sks: int = Field(ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(BaseModel):
    id: int
    kode: str
    nama: str
    sks: int
    deskripsi: str | None = None

    model_config = {"from_attributes": True}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int | None = None, db: Session = Depends(get_db)):
    query = select(Matkul).order_by(Matkul.id)
    if sks is not None:
        query = query.where(Matkul.sks == sks)
    if batas is not None:
        query = query.limit(batas)
    return db.scalars(query).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if matkul is None:
        raise HTTPException(status_code=404, detail="Matkul tidak ditemukan")
    return matkul


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(data: MatkulIn, db: Session = Depends(get_db)):
    sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == data.kode))
    if sudah_ada is not None:
        raise HTTPException(status_code=409, detail="Kode sudah ada")
    matkul = Matkul(kode=data.kode, nama=data.nama, sks=data.sks, deskripsi=data.deskripsi)
    db.add(matkul)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Kode sudah ada")
    db.refresh(matkul)
    return matkul


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, data: MatkulIn, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if matkul is None:
        raise HTTPException(status_code=404, detail="Matkul tidak ditemukan")
    matkul.nama = data.nama
    matkul.sks = data.sks
    matkul.deskripsi = data.deskripsi
    db.commit()
    db.refresh(matkul)
    return matkul


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if matkul is None:
        raise HTTPException(status_code=404, detail="Matkul tidak ditemukan")
    db.delete(matkul)
    db.commit()
    return None

class KategoriOut(BaseModel):
    id: int
    nama: str

    model_config = {"from_attributes": True}


class ItemIn(BaseModel):
    judul: str
    kategori_id: int
    daerah_asal: str
    waktu_masak: int = Field(gt=0)
    tingkat_kesulitan: Literal["Mudah", "Sedang", "Sulit"]


class ItemOut(BaseModel):
    id: int
    judul: str
    kategori_id: int
    kategori: str
    daerah_asal: str
    waktu_masak: int
    tingkat_kesulitan: str


def ke_item_out(item: Item, nama_kategori: str) -> ItemOut:
    return ItemOut(
        id=item.id,
        judul=item.judul,
        kategori_id=item.kategori_id,
        kategori=nama_kategori,
        daerah_asal=item.daerah_asal,
        waktu_masak=item.waktu_masak,
        tingkat_kesulitan=item.tingkat_kesulitan,
    )


@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: Session = Depends(get_db)):
    return db.scalars(select(Kategori).order_by(Kategori.id)).all()


@app.get("/item", response_model=list[ItemOut])
def daftar_item(db: Session = Depends(get_db)):
    baris = db.execute(
        select(Item, Kategori.nama).join(Kategori, Kategori.id == Item.kategori_id).order_by(Item.id)
    ).all()
    return [ke_item_out(item, nama) for item, nama in baris]


@app.get("/item/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: Session = Depends(get_db)):
    baris = db.execute(
        select(Item, Kategori.nama).join(Kategori, Kategori.id == Item.kategori_id).where(Item.id == item_id)
    ).first()
    if baris is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    item, nama = baris
    return ke_item_out(item, nama)


@app.post("/item", response_model=ItemOut, status_code=201)
def tambah_item(data: ItemIn, db: Session = Depends(get_db)):
    kategori = db.get(Kategori, data.kategori_id)
    if kategori is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    item = Item(
        judul=data.judul,
        kategori_id=data.kategori_id,
        daerah_asal=data.daerah_asal,
        waktu_masak=data.waktu_masak,
        tingkat_kesulitan=data.tingkat_kesulitan,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return ke_item_out(item, kategori.nama)


@app.put("/item/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, data: ItemIn, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    kategori = db.get(Kategori, data.kategori_id)
    if kategori is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    item.judul = data.judul
    item.kategori_id = data.kategori_id
    item.daerah_asal = data.daerah_asal
    item.waktu_masak = data.waktu_masak
    item.tingkat_kesulitan = data.tingkat_kesulitan
    db.commit()
    db.refresh(item)
    return ke_item_out(item, kategori.nama)


@app.delete("/item/{item_id}", status_code=204)
def hapus_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    db.delete(item)
    db.commit()
    return None

# === Tugas 4: Fitur AI — Saran Kategori ===
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.subq.ai/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "subq-savant-1.4")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")


class JudulIn(BaseModel):
    judul: str = Field(min_length=3, max_length=100)


class SaranOut(BaseModel):
    kategori: str


@app.post("/saran-kategori", response_model=SaranOut)
async def saran_kategori(data: JudulIn, db: Session = Depends(get_db)):
    daftar = db.scalars(select(Kategori.nama).order_by(Kategori.id)).all()
    prompt = (
        "Kamu adalah pengklasifikasi resep masakan Nusantara. "
        f"Pilih SATU kategori yang paling cocok untuk judul resep dari daftar ini: {daftar}. "
        "Balas HANYA dengan nama kategorinya, tanpa tanda baca atau kata lain."
    )
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            res = await client.post(
                f"{LLM_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {LLM_API_KEY}"},
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": data.judul},
                    ],
                },
            )
            res.raise_for_status()
        jawaban = res.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        raise HTTPException(status_code=502, detail="Layanan AI tidak dapat memberikan saran yang valid")
    if jawaban not in daftar:
        raise HTTPException(status_code=502, detail="Layanan AI tidak dapat memberikan saran yang valid")
    return SaranOut(kategori=jawaban)