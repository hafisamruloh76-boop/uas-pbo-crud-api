"""
UJIAN AKHIR SEMESTER GANJIL 2026/2027
Mata Kuliah : Pemrograman Berorientasi Objek #41
Dosen       : Ardian Webi Kirda, S.Kom., M.Eng
NIM         : STI202504232
Nama        : Hafis Amruloh

Studi Kasus : Sistem Manajemen Data Produk (CRUD REST API berbasis OOP)
Teknologi   : Python, Flask, SQLite3 (Built-in)
"""

import sqlite3
from flask import Flask, jsonify, request


# ==========================================
# 1. CLASS MODEL (Representasi Data)
# ==========================================
class Produk:
    def __init__(self, id_produk=None, nama="", kategori="", harga=0, stok=0):
        self.id_produk = id_produk
        self.nama = nama
        self.kategori = kategori
        self.harga = harga
        self.stok = stok

    def to_dict(self):
        """Mengubah objek Produk menjadi dictionary agar mudah dikonversi ke JSON."""
        return {
            "id": self.id_produk,
            "nama": self.nama,
            "kategori": self.kategori,
            "harga": self.harga,
            "stok": self.stok,
        }


# ==========================================
# 2. CLASS DATABASE (Pengelolaan Koneksi DB)
# ==========================================
class Database:
    def __init__(self, db_name="produk.db"):
        self.db_name = db_name
        self._init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Membuat tabel produk secara otomatis jika belum ada."""
        with self.get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS produk (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    harga INTEGER NOT NULL,
                    stok INTEGER NOT NULL
                )
                """
            )
            conn.commit()


# ==========================================
# 3. CLASS SERVICE (Logika Bisnis / CRUD)
# ==========================================
class ProdukService:
    def __init__(self, db: Database):
        self.db = db

    def get_all(self):
        """READ: Mengambil semua data produk."""
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM produk").fetchall()
            return [
                Produk(
                    id_produk=row["id"],
                    nama=row["nama"],
                    kategori=row["kategori"],
                    harga=row["harga"],
                    stok=row["stok"],
                ).to_dict()
                for row in rows
            ]

    def get_by_id(self, id_produk: int):
        """READ: Mengambil satu data produk berdasarkan ID."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM produk WHERE id = ?", (id_produk,)
            ).fetchone()
            if row is None:
                return None
            return Produk(
                id_produk=row["id"],
                nama=row["nama"],
                kategori=row["kategori"],
                harga=row["harga"],
                stok=row["stok"],
            ).to_dict()

    def create(self, produk: Produk):
        """CREATE: Menambahkan produk baru ke database."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO produk (nama, kategori, harga, stok)
                VALUES (?, ?, ?, ?)
                """,
                (produk.nama, produk.kategori, produk.harga, produk.stok),
            )
            conn.commit()
            produk.id_produk = cursor.lastrowid
            return produk.to_dict()

    def update(self, id_produk: int, data: dict):
        """UPDATE: Memperbarui data produk berdasarkan ID."""
        existing = self.get_by_id(id_produk)
        if existing is None:
            return None

        nama = data.get("nama", existing["nama"])
        kategori = data.get("kategori", existing["kategori"])
        harga = data.get("harga", existing["harga"])
        stok = data.get("stok", existing["stok"])

        with self.db.get_connection() as conn:
            conn.execute(
                """
                UPDATE produk
                SET nama = ?, kategori = ?, harga = ?, stok = ?
                WHERE id = ?
                """,
                (nama, kategori, harga, stok, id_produk),
            )
            conn.commit()

        return self.get_by_id(id_produk)

    def delete(self, id_produk: int):
        """DELETE: Menghapus produk berdasarkan ID."""
        existing = self.get_by_id(id_produk)
        if existing is None:
            return False

        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM produk WHERE id = ?", (id_produk,))
            conn.commit()
        return True


# ==========================================
# 4. CLASS REST API (Controller / Routing)
# ==========================================
class ProdukAPI:
    def __init__(self):
        self.app = Flask(__name__)
        self.db = Database("produk.db")
        self.service = ProdukService(self.db)
        self._register_routes()

    def _register_routes(self):
        self.app.add_url_rule("/", "home", self.home, methods=["GET"])
        self.app.add_url_rule(
            "/api/produk", "get_all_produk", self.get_all_produk, methods=["GET"]
        )
        self.app.add_url_rule(
            "/api/produk/<int:id_produk>",
            "get_produk",
            self.get_produk,
            methods=["GET"],
        )
        self.app.add_url_rule(
            "/api/produk", "create_produk", self.create_produk, methods=["POST"]
        )
        self.app.add_url_rule(
            "/api/produk/<int:id_produk>",
            "update_produk",
            self.update_produk,
            methods=["PUT"],
        )
        self.app.add_url_rule(
            "/api/produk/<int:id_produk>",
            "delete_produk",
            self.delete_produk,
            methods=["DELETE"],
        )

    def home(self):
        return jsonify(
            {
                "status": "success",
                "message": "REST API Manajemen Produk (OOP) aktif!",
                "author": "Hafis Amruloh (STI202504232)",
                "endpoints": {
                    "GET /api/produk": "Ambil semua data produk",
                    "GET /api/produk/<id>": "Ambil detail produk berdasarkan ID",
                    "POST /api/produk": "Tambah produk baru",
                    "PUT /api/produk/<id>": "Update data produk",
                    "DELETE /api/produk/<id>": "Hapus produk",
                },
            }
        )

    def get_all_produk(self):
        data = self.service.get_all()
        return jsonify({"status": "success", "total": len(data), "data": data}), 200

    def get_produk(self, id_produk):
        data = self.service.get_by_id(id_produk)
        if not data:
            return (
                jsonify({"status": "error", "message": "Produk tidak ditemukan"}),
                404,
            )
        return jsonify({"status": "success", "data": data}), 200

    def create_produk(self):
        body = request.get_json(silent=True) or {}
        required_fields = ["nama", "kategori", "harga", "stok"]
        for field in required_fields:
            if field not in body:
                return (
                    jsonify(
                        {
                            "status": "error",
                            "message": f"Field '{field}' wajib diisi",
                        }
                    ),
                    400,
                )

        produk = Produk(
            nama=str(body["nama"]).strip(),
            kategori=str(body["kategori"]).strip(),
            harga=int(body["harga"]),
            stok=int(body["stok"]),
        )
        created = self.service.create(produk)
        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Produk berhasil ditambahkan",
                    "data": created,
                }
            ),
            201,
        )

    def update_produk(self, id_produk):
        body = request.get_json(silent=True) or {}
        updated = self.service.update(id_produk, body)
        if not updated:
            return (
                jsonify({"status": "error", "message": "Produk tidak ditemukan"}),
                404,
            )
        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Produk berhasil diperbarui",
                    "data": updated,
                }
            ),
            200,
        )

    def delete_produk(self, id_produk):
        deleted = self.service.delete(id_produk)
        if not deleted:
            return (
                jsonify({"status": "error", "message": "Produk tidak ditemukan"}),
                404,
            )
        return (
            jsonify({"status": "success", "message": "Produk berhasil dihapus"}),
            200,
        )

    def run(self, host="127.0.0.1", port=5000, debug=True):
        self.app.run(host=host, port=port, debug=debug)


# ==========================================
# 5. ENTRY POINT PROGRAM
# ==========================================
if __name__ == "__main__":
    api = ProdukAPI()
    api.run()