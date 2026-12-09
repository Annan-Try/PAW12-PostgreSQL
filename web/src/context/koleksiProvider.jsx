import { useEffect, useState } from "react";
import { KoleksiContext } from "./koleksiContext.js";

const API = "http://localhost:8000";

function dariApi(x) {
  return {
    id: String(x.id),
    judul: x.judul,
    kategori: x.kategori,
    daerahAsal: x.daerah_asal,
    waktuMasak: x.waktu_masak,
    tingkatKesulitan: x.tingkat_kesulitan,
  };
}

function rapikanKesulitan(teks) {
  return teks.charAt(0).toUpperCase() + teks.slice(1).toLowerCase();
}

export function KoleksiProvider({ children }) {
  const [items, setItems] = useState([]);
  const [kategori, setKategori] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function muat() {
      try {
        const [resItem, resKategori] = await Promise.all([
          fetch(`${API}/item`),
          fetch(`${API}/kategori`),
        ]);
        if (!resItem.ok)
          throw new Error(`Gagal memuat data (status ${resItem.status})`);
        if (!resKategori.ok)
          throw new Error(
            `Gagal memuat kategori (status ${resKategori.status})`,
          );
        setItems((await resItem.json()).map(dariApi));
        setKategori(await resKategori.json());
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    muat();
  }, []);

  const tambah = async (item) => {
    const kat = kategori.find((k) => k.nama === item.kategori);
    if (!kat) {
      setError(`Kategori "${item.kategori}" tidak ditemukan di basis data`);
      return;
    }
    try {
      const res = await fetch(`${API}/item`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          judul: item.judul,
          kategori_id: kat.id,
          daerah_asal: item.daerahAsal,
          waktu_masak: Number(item.waktuMasak),
          tingkat_kesulitan: rapikanKesulitan(item.tingkatKesulitan),
        }),
      });
      if (!res.ok) throw new Error(`Gagal menyimpan (status ${res.status})`);
      const baru = dariApi(await res.json());
      setItems((lama) => [...lama, baru]);
    } catch (err) {
      setError(err.message);
    }
  };

  const hapus = async (id) => {
    try {
      const res = await fetch(`${API}/item/${id}`, { method: "DELETE" });
      if (!res.ok) throw new Error(`Gagal menghapus (status ${res.status})`);
      setItems((lama) => lama.filter((item) => item.id !== id));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <KoleksiContext.Provider value={{ items, loading, error, tambah, hapus }}>
      {children}
    </KoleksiContext.Provider>
  );
}
