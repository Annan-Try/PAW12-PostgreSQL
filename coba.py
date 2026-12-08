from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul

with Session(engine) as db:
    db.add(Matkul(kode="IF25-21026", nama="Komputasi Awan", sks=3))
    # db.commit() sengaja dihapus untuk percobaan soal 4

    daftar = db.scalars(
        select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    ).all()
    for m in daftar:
        print(m.kode, m.nama, m.sks)