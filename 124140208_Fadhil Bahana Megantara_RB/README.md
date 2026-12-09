# Pyramid Mahasiswa API — Tugas Pertemuan 6

**Nama:** Fadhil Bahana Megantara
**NIM:** 124140208
**Kelas:** RB

## Deskripsi

RESTful API dengan **Pyramid**, **SQLAlchemy ORM**, **Alembic**, dan **PostgreSQL** untuk mengelola data **Mahasiswa** (dari praktikum) dan **Matakuliah** (tugas). Setiap entitas punya lima endpoint CRUD dengan respons JSON.

### Model `Matakuliah` (tabel `matakuliah`)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | Integer | Primary key, autoincrement |
| `kode_mk` | Text | Unik, wajib (contoh: IF2110). Disimpan dalam huruf kapital |
| `nama_mk` | Text | Wajib (contoh: Pemrograman Web) |
| `sks` | Integer | Wajib, harus > 0 |
| `semester` | Integer | Wajib, harus > 0 |

Method `to_dict()` dipakai untuk serialisasi ke JSON.

### Endpoint

| Method | URL | Keterangan | Status |
|---|---|---|---|
| GET | `/api/matakuliah` | Daftar semua matakuliah | 200 |
| GET | `/api/matakuliah/{id}` | Detail matakuliah | 200 / 404 |
| POST | `/api/matakuliah` | Tambah matakuliah | 201 / 400 |
| PUT | `/api/matakuliah/{id}` | Ubah sebagian/semua field | 200 / 400 / 404 |
| DELETE | `/api/matakuliah/{id}` | Hapus matakuliah | 200 / 404 |
| GET | `/api/mahasiswa` | Daftar semua mahasiswa | 200 |
| GET | `/api/mahasiswa/{id}` | Detail mahasiswa | 200 / 404 |
| POST | `/api/mahasiswa` | Tambah mahasiswa | 201 / 400 |
| PUT | `/api/mahasiswa/{id}` | Ubah mahasiswa | 200 / 400 / 404 |
| DELETE | `/api/mahasiswa/{id}` | Hapus mahasiswa | 200 / 404 |

Validasi POST/PUT matakuliah mengembalikan **400** jika:

- body bukan objek JSON
- ada field wajib yang kosong (khusus POST)
- `sks`/`semester` bukan bilangan bulat, atau bernilai ≤ 0
- `kode_mk` sudah dipakai matakuliah lain

Semua route didaftarkan di `routes.py` dengan predikat `request_method`.

## Struktur Proyek

```
124140208_Fadhil Bahana Megantara_RB/
├── development.ini
├── production.ini
├── pytest.ini
├── setup.py
├── MANIFEST.in
├── README.md
├── .gitignore
├── tests/
│   ├── conftest.py
│   ├── test_mahasiswa.py
│   └── test_matakuliah.py
└── pyramid_mahasiswa/
    ├── __init__.py
    ├── routes.py
    ├── alembic/
    │   ├── env.py
    │   ├── script.py.mako
    │   └── versions/
    │       ├── 20261209_99f21a42deb0.py   # create mahasiswa table
    │       └── 20261209_19ba1d9db447.py   # create matakuliah table
    ├── models/
    │   ├── __init__.py
    │   ├── meta.py
    │   ├── mahasiswa.py
    │   └── matakuliah.py
    ├── scripts/
    │   └── initialize_db.py
    └── views/
        ├── default.py
        ├── notfound.py
        ├── mahasiswa.py
        └── matakuliah.py
```

## Instalasi & Menjalankan

### 1. Siapkan PostgreSQL

```sql
CREATE USER pyramid_user WITH PASSWORD 'pyramid_pass';
CREATE DATABASE pyramid_mahasiswa OWNER pyramid_user;
```

Koneksi diatur di `development.ini`:

```ini
sqlalchemy.url = postgresql+psycopg2://pyramid_user:pyramid_pass@localhost:5432/pyramid_mahasiswa
```

> `+psycopg2` ditulis eksplisit karena SQLAlchemy 2.1 memakai driver `psycopg` (v3) sebagai default untuk `postgresql://`.

### 2. Virtual environment & instalasi

```bash
python -m venv venv
# Windows: venv\Scripts\activate    Linux/macOS: source venv/bin/activate
pip install --upgrade pip setuptools
pip install -e ".[testing]"
```

### 3. Migrasi database (Alembic)

```bash
alembic -c development.ini upgrade head
```

Migrasi matakuliah dibuat dengan:

```bash
alembic -c development.ini revision --autogenerate -m "create matakuliah table"
```

### 4. Data awal (seeding)

```bash
initialize_pyramid_mahasiswa_db development.ini
```

Script ini menambahkan 2 mahasiswa dan 4 matakuliah (IF2110, IF3028, IF2240, IF3130). Data yang sudah ada dilewati, jadi aman dijalankan berulang kali.

### 5. Jalankan server

```bash
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`.

### 6. Unit test (opsional)

```bash
pytest -q
```

Test memakai database SQLite sementara, jadi tidak mengubah data PostgreSQL. Hasil: `11 passed`.

## Contoh Pengujian cURL

```bash
# GET semua
curl http://localhost:6543/api/matakuliah

# GET detail
curl http://localhost:6543/api/matakuliah/1

# POST
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk": "IF3150", "nama_mk": "Kecerdasan Buatan", "sks": 3, "semester": 5}'

# PUT
curl -X PUT http://localhost:6543/api/matakuliah/5 \
  -H "Content-Type: application/json" \
  -d '{"sks": 4}'

# DELETE
curl -X DELETE http://localhost:6543/api/matakuliah/5

# Validasi gagal (400)
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk": "IF9999", "nama_mk": "X", "sks": 0, "semester": 1}'
```

> Di PowerShell Windows, gunakan `curl.exe` dan escape tanda kutip, atau gunakan Postman.

Contoh respons:

```json
// POST /api/matakuliah  -> 201
{"success": true, "matakuliah": {"id": 5, "kode_mk": "IF3150", "nama_mk": "Kecerdasan Buatan", "sks": 3, "semester": 5}}

// GET /api/matakuliah/999 -> 404
{"error": "Matakuliah tidak ditemukan"}

// POST dengan sks 0 -> 400
{"error": "sks harus lebih dari 0"}
```

## Screenshot Pengujian

> Ganti dengan screenshot cURL/Postman milikmu untuk semua endpoint.

### Mahasiswa
![GET list mahasiswa](screenshots/mhs_list.png)
![GET detail mahasiswa](screenshots/mhs_detail.png)
![POST mahasiswa](screenshots/mhs_post.png)
![PUT mahasiswa](screenshots/mhs_put.png)
![DELETE mahasiswa](screenshots/mhs_delete.png)

### Matakuliah
![GET list matakuliah](screenshots/mk_list.png)
![GET detail matakuliah](screenshots/mk_detail.png)
![POST matakuliah](screenshots/mk_post.png)
![PUT matakuliah](screenshots/mk_put.png)
![DELETE matakuliah](screenshots/mk_delete.png)
