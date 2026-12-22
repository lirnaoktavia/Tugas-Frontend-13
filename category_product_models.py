from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# TABEL 1: KATEGORI (Induk dari SubKategori - Relasi 1:N)
class Kategori(db.Model):
    __tablename__ = 'kategori'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_kategori = db.Column(db.String(100), nullable=False)
    kode_kategori = db.Column(db.String(20), nullable=False)
    deskripsi = db.Column(db.String(200), nullable=False)

    daftar_subkategori = db.relationship('SubKategori', backref='kategori', lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "nama_kategori": self.nama_kategori,
            "kode_kategori": self.kode_kategori,
            "deskripsi": self.deskripsi,
            "jumlah_subkategori": len(self.daftar_subkategori)
        }


# TABEL 2: SUB_KATEGORI (Anak dari Kategori & Induk dari ItemKategori - Relasi 1:N)
class SubKategori(db.Model):
    __tablename__ = 'sub_kategori'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_subkategori = db.Column(db.String(100), nullable=False)
    keterangan = db.Column(db.String(150), nullable=False)
    prioritas = db.Column(db.Integer, default=1, nullable=False)
    kategori_id = db.Column(db.Integer, db.ForeignKey('kategori.id'), nullable=False)

    daftar_item = db.relationship('ItemKategori', backref='subkategori', lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "nama_subkategori": self.nama_subkategori,
            "keterangan": self.keterangan,
            "prioritas": self.prioritas,
            "kategori_id": self.kategori_id,
            "induk_kategori": self.kategori.nama_kategori if self.kategori else None,
            "jumlah_item": len(self.daftar_item)
        }


# TABEL 3: ITEM_KATEGORI (Anak dari SubKategori)
class ItemKategori(db.Model):
    __tablename__ = 'item_kategori'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_item = db.Column(db.String(100), nullable=False)
    kode_sku = db.Column(db.String(100), nullable=False)
    tanggal_rilis = db.Column(db.String(20), nullable=False)
    status_item = db.Column(db.String(50), default="Aktif", nullable=False)
    subkategori_id = db.Column(db.Integer, db.ForeignKey('sub_kategori.id'), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "nama_item": self.nama_item,
            "kode_sku": self.kode_sku,
            "tanggal_rilis": self.tanggal_rilis,
            "status_item": self.status_item,
            "subkategori_id": self.subkategori_id,
            "nama_subkategori": self.subkategori.nama_subkategori if self.subkategori else None,
            "induk_kategori": self.subkategori.kategori.nama_kategori if (self.subkategori and self.subkategori.kategori) else None
        }
