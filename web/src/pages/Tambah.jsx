import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi.js'
import './Tambah.css'

const AWAL = { judul: '', kategori: '', waktuMasak: '', tingkatKesulitan: 'sedang', daerahAsal: '' }

export default function Tambah() {
  const { items, tambah } = useKoleksi()
  const navigate = useNavigate()
  const [form, setForm] = useState(AWAL)
  const [galatJudul, setGalatJudul] = useState('')
  const [galatWaktuMasak, setGalatWaktuMasak] = useState('')
  const [galatKategori, setGalatKategori] = useState('')
  const [galatTingkatKesulitan, setGalatTingkatKesulitan] = useState('')
  const [galatDaerahAsal, setGalatDaerahAsal] = useState('')

  const daftarKategori = [...new Set(items.map((item) => item.kategori))].sort()

  const ubah = (e) => setForm({ ...form, [e.target.name]: e.target.value })

const [saranMemuat, setSaranMemuat] = useState(false)
const [saranGalat, setSaranGalat] = useState('')
const [saranInfo, setSaranInfo] = useState('')
const saranKontrolRef = useRef(null)

const sarankan = async () => {
  setSaranGalat('')
  setSaranInfo('')
  if (form.judul.trim().length < 3) {
    setSaranGalat('Isi judul dulu (minimal 3 karakter) sebelum meminta saran.')
    return
  }
  setSaranMemuat(true)
  const kontrol = new AbortController()
  saranKontrolRef.current = kontrol
  try {
    const res = await fetch('http://localhost:8000/saran-kategori', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ judul: form.judul.trim() }),
      signal: kontrol.signal,
    })
    if (!res.ok) {
      const data = await res.json().catch(() => null)
      throw new Error(typeof data?.detail === 'string' ? data.detail : `Saran gagal (status ${res.status}).`)
    }
    const data = await res.json()
    setForm((lama) => ({ ...lama, kategori: data.kategori }))
    setSaranInfo(`kategori "${data.kategori}" sudah terisi dari saran AI — masih bisa kamu ubah.`)
  } catch (err) {
    if (err.name === 'AbortError') {
      setSaranGalat('Permintaan saran dibatalkan.')
    } else if (err instanceof TypeError) {
      setSaranGalat('Tidak dapat terhubung ke server. Pastikan server FastAPI menyala.')
    } else {
      setSaranGalat(err.message)
    }
  } finally {
    setSaranMemuat(false)
    saranKontrolRef.current = null
  }
}

const batalSaran = () => saranKontrolRef.current?.abort()

  const simpan = (e) => {
    e.preventDefault()
    setGalatJudul('')
    setGalatWaktuMasak('')
    setGalatKategori('')
    setGalatTingkatKesulitan('')
    setGalatDaerahAsal('')

    let valid = true
    if (form.judul.trim().length < 3) {
      setGalatJudul('Judul wajib diisi, minimal 3 karakter.')
      valid = false
    }
    if (form.waktuMasak < 10) {
      setGalatWaktuMasak('Waktu Masak wajib diisi, minimal 10 menit.')
    }
    if (!form.kategori) {
      setGalatKategori('Kategori wajib dipilih.')
    }
    if (!form.daerahAsal) {
      setGalatDaerahAsal('Daerah Asal wajib diisi.')
    }
    if (!valid) return
    tambah({ ...form, judul: form.judul.trim() })
    navigate('/koleksi')
  }

  return (
    <form className="formulir" onSubmit={simpan} noValidate>
      <h1>Tambah Resep</h1>

      <label htmlFor="judul">Judul</label>
      <input id="judul" name="judul" value={form.judul} onChange={ubah} placeholder="Contoh: Bika Ambon" />
      {galatJudul && <p role="alert">{galatJudul}</p>}

      <label htmlFor="kategori">Kategori</label>
      <select id="kategori" name="kategori" value={form.kategori} onChange={ubah} >
        <option></option>
        {daftarKategori.map((kategori) => (
          <option key={kategori} value={kategori}>
            {kategori}
          </option>
        ))}
      </select>
      {galatKategori && <p role="alert">{galatKategori}</p>}
      <div>
  <button type="button" onClick={sarankan} disabled={saranMemuat}>
    {saranMemuat ? 'Menyarankan…' : 'Sarankan Kategori'}
  </button>
  {saranMemuat && (
    <button type="button" onClick={batalSaran}>
      Batal
    </button>
  )}
</div>
{saranMemuat && <p role="status">Sedang meminta saran AI… perkiraan beberapa detik.</p>}
{saranInfo && (
  <p>
    <em>Dibuat AI</em> — {saranInfo}
  </p>
)}
{saranGalat && <p role="alert">{saranGalat}</p>}

      <label htmlFor="waktuMasak">Waktu Masak</label>
      <input id="waktuMasak" name="waktuMasak" type="number" value={form.waktuMasak} onChange={ubah} placeholder="Contoh: 120" />
      {galatWaktuMasak && <p role="alert">{galatWaktuMasak}</p>}

      <label htmlFor="tingkatKesulitan">Tingkat Kesulitan</label>
      <select id="tingkatKesulitan" name="tingkatKesulitan" value={form.tingkatKesulitan} onChange={ubah}>
        <option value="Mudah">Mudah</option>
        <option value="Sedang">Sedang</option>
        <option value="Sulit">Sulit</option>
      </select>

      <label htmlFor="daerahAsal">Daerah Asal</label>
      <input id="daerahAsal" name="daerahAsal" value={form.daerahAsal} onChange={ubah} placeholder="Contoh: Jawa Barat" />
      {galatDaerahAsal && <p role="alert">{galatDaerahAsal}</p>}

      <button type="submit">Simpan</button>
    </form>
  )
}