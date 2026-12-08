from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])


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