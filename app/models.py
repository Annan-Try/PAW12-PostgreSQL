from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Matkul(Base):
    __tablename__ = "matkul"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(Integer, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)


class Item(Base):
    __tablename__ = "item"

    __table_args__ = (
        CheckConstraint("waktu_masak > 0", name="item_waktu_masak_positif"),
        CheckConstraint(
            "tingkat_kesulitan IN ('Mudah', 'Sedang', 'Sulit')",
            name="item_kesulitan_valid",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    judul: Mapped[str] = mapped_column(String(100), nullable=False)
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id"), nullable=False)
    daerah_asal: Mapped[str] = mapped_column(String(100), nullable=False)
    waktu_masak: Mapped[int] = mapped_column(Integer, nullable=False)
    tingkat_kesulitan: Mapped[str] = mapped_column(String(10), nullable=False)