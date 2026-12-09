from sqlalchemy import Column, Integer, Text

from .meta import Base


class Matakuliah(Base):
    """Model untuk tabel ``matakuliah``."""

    __tablename__ = 'matakuliah'

    id = Column(Integer, primary_key=True, autoincrement=True)
    kode_mk = Column(Text, unique=True, nullable=False)  # contoh: IF2110
    nama_mk = Column(Text, nullable=False)  # contoh: Pemrograman Web
    sks = Column(Integer, nullable=False)  # contoh: 3
    semester = Column(Integer, nullable=False)  # contoh: 5

    def to_dict(self):
        """Serialisasi objek ke dictionary (siap dijadikan JSON)."""
        return {
            'id': self.id,
            'kode_mk': self.kode_mk,
            'nama_mk': self.nama_mk,
            'sks': self.sks,
            'semester': self.semester,
        }
