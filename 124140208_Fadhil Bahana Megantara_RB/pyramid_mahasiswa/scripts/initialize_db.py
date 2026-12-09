import argparse
import datetime
import sys

from pyramid.paster import bootstrap, setup_logging
from sqlalchemy.exc import OperationalError

from .. import models

MAHASISWA_AWAL = [
    {'nim': '12345', 'nama': 'Budi Santoso', 'jurusan': 'Teknik Informatika',
     'tanggal_lahir': datetime.date(2001, 5, 15), 'alamat': 'Bandar Lampung'},
    {'nim': '54321', 'nama': 'Siti Aminah', 'jurusan': 'Sistem Informasi',
     'tanggal_lahir': datetime.date(2002, 3, 20), 'alamat': 'Metro'},
]

MATAKULIAH_AWAL = [
    {'kode_mk': 'IF2110', 'nama_mk': 'Algoritma dan Struktur Data',
     'sks': 4, 'semester': 3},
    {'kode_mk': 'IF3028', 'nama_mk': 'Pengembangan Aplikasi Web',
     'sks': 3, 'semester': 5},
    {'kode_mk': 'IF2240', 'nama_mk': 'Basis Data',
     'sks': 3, 'semester': 3},
    {'kode_mk': 'IF3130', 'nama_mk': 'Jaringan Komputer',
     'sks': 3, 'semester': 5},
]


def setup_models(dbsession):
    """
    Add or update models / fixtures in the database.

    Data hanya ditambahkan jika belum ada, sehingga script aman
    dijalankan berulang kali.
    """
    for data in MAHASISWA_AWAL:
        if not dbsession.query(models.Mahasiswa).filter_by(
                nim=data['nim']).first():
            dbsession.add(models.Mahasiswa(**data))

    for data in MATAKULIAH_AWAL:
        if not dbsession.query(models.Matakuliah).filter_by(
                kode_mk=data['kode_mk']).first():
            dbsession.add(models.Matakuliah(**data))


def parse_args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        'config_uri',
        help='Configuration file, e.g., development.ini',
    )
    return parser.parse_args(argv[1:])


def main(argv=sys.argv):
    args = parse_args(argv)
    setup_logging(args.config_uri)
    env = bootstrap(args.config_uri)

    try:
        with env['request'].tm:
            dbsession = env['request'].dbsession
            setup_models(dbsession)
        print('Data awal mahasiswa & matakuliah berhasil ditambahkan.')
    except OperationalError:
        print('''
Pyramid is having a problem using your SQL database.

Your database should be up and running before you
initialize your project. Make sure your database server
is running and your connection string in development.ini
is correctly configured.
''')
