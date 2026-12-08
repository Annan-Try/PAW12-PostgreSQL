INSERT INTO mahasiswa (nim, nama)
VALUES ('124140061', 'Annan Try Muhammad Cintoro');

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
VALUES (4, 1, 3), (4, 2, 3), (4, 3, 3);

SELECT mahasiswa.nama AS nama_mahasiswa,
       matkul.nama AS nama_matkul,
       matkul.sks
FROM krs
JOIN mahasiswa ON mahasiswa.id = krs.mahasiswa_id
JOIN matkul ON matkul.id = krs.matkul_id
WHERE krs.semester = 3
ORDER BY mahasiswa.nama, matkul.nama;

SELECT mahasiswa.nama, SUM(matkul.sks) AS total_sks
FROM krs
JOIN mahasiswa ON mahasiswa.id = krs.mahasiswa_id
JOIN matkul ON matkul.id = krs.matkul_id
WHERE krs.semester = 3
GROUP BY mahasiswa.nama
HAVING SUM(matkul.sks) > 6
ORDER BY total_sks DESC;