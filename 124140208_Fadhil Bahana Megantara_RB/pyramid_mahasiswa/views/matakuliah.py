from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

from ..models import Matakuliah

REQUIRED_FIELDS = ('kode_mk', 'nama_mk', 'sks', 'semester')
TEXT_FIELDS = ('kode_mk', 'nama_mk')
INT_FIELDS = ('sks', 'semester')


def _bad_request(message):
    return HTTPBadRequest(json_body={'error': message})


def _get_or_404(request):
    """Mengambil matakuliah berdasarkan id di URL atau raise 404."""
    mk_id = request.matchdict['id']
    if not mk_id.isdigit():
        raise HTTPNotFound(json_body={'error': 'Matakuliah tidak ditemukan'})
    matakuliah = request.dbsession.get(Matakuliah, int(mk_id))
    if matakuliah is None:
        raise HTTPNotFound(json_body={'error': 'Matakuliah tidak ditemukan'})
    return matakuliah


def _read_json(request):
    """Membaca body JSON; mengembalikan None jika tidak valid."""
    try:
        data = request.json_body
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def _validate(data, partial=False):
    """Validasi & normalisasi input matakuliah.

    Args:
        data (dict): Data dari request.
        partial (bool): True untuk PUT (field boleh sebagian).

    Returns:
        tuple[dict, str | None]: (data bersih, pesan error atau None).
    """
    if not partial:
        missing = [f for f in REQUIRED_FIELDS
                   if data.get(f) is None or data.get(f) == '']
        if missing:
            return None, f"Field wajib tidak lengkap: {', '.join(missing)}"

    clean = {}
    for field in TEXT_FIELDS:
        if field in data:
            value = data[field]
            if not isinstance(value, str) or not value.strip():
                return None, f'{field} harus berupa teks dan tidak kosong'
            clean[field] = value.strip()

    for field in INT_FIELDS:
        if field in data:
            value = data[field]
            # bool adalah turunan int di Python, jadi ditolak secara eksplisit
            if isinstance(value, bool):
                return None, f'{field} harus berupa bilangan bulat'
            if isinstance(value, str) and value.strip().isdigit():
                value = int(value)
            if not isinstance(value, int):
                return None, f'{field} harus berupa bilangan bulat'
            if value <= 0:
                return None, f'{field} harus lebih dari 0'
            clean[field] = value

    if 'kode_mk' in clean:
        clean['kode_mk'] = clean['kode_mk'].upper()

    if partial and not clean:
        return None, 'Tidak ada field yang diubah'
    return clean, None


def _kode_sudah_dipakai(request, kode_mk, kecuali_id=None):
    query = request.dbsession.query(Matakuliah).filter(
        Matakuliah.kode_mk == kode_mk)
    if kecuali_id is not None:
        query = query.filter(Matakuliah.id != kecuali_id)
    return query.first() is not None


@view_config(route_name='matakuliah_list', renderer='json')
def matakuliah_list(request):
    """GET /api/matakuliah - daftar seluruh matakuliah."""
    rows = request.dbsession.query(Matakuliah).order_by(
        Matakuliah.semester, Matakuliah.kode_mk).all()
    return {'matakuliahs': [mk.to_dict() for mk in rows]}


@view_config(route_name='matakuliah_detail', renderer='json')
def matakuliah_detail(request):
    """GET /api/matakuliah/{id} - detail matakuliah (404 jika tidak ada)."""
    return {'matakuliah': _get_or_404(request).to_dict()}


@view_config(route_name='matakuliah_add', renderer='json')
def matakuliah_add(request):
    """POST /api/matakuliah - tambah matakuliah (400 jika tidak valid)."""
    data = _read_json(request)
    if data is None:
        return _bad_request('Body harus berupa objek JSON')

    clean, error = _validate(data)
    if error:
        return _bad_request(error)
    if _kode_sudah_dipakai(request, clean['kode_mk']):
        return _bad_request(f"kode_mk {clean['kode_mk']} sudah terdaftar")

    matakuliah = Matakuliah(**clean)
    request.dbsession.add(matakuliah)
    request.dbsession.flush()  # agar id langsung terisi
    request.response.status = 201
    return {'success': True, 'matakuliah': matakuliah.to_dict()}


@view_config(route_name='matakuliah_update', renderer='json')
def matakuliah_update(request):
    """PUT /api/matakuliah/{id} - ubah data matakuliah."""
    matakuliah = _get_or_404(request)
    data = _read_json(request)
    if data is None:
        return _bad_request('Body harus berupa objek JSON')

    clean, error = _validate(data, partial=True)
    if error:
        return _bad_request(error)
    if 'kode_mk' in clean and _kode_sudah_dipakai(
            request, clean['kode_mk'], kecuali_id=matakuliah.id):
        return _bad_request(f"kode_mk {clean['kode_mk']} sudah terdaftar")

    for field, value in clean.items():
        setattr(matakuliah, field, value)
    request.dbsession.flush()
    return {'success': True, 'matakuliah': matakuliah.to_dict()}


@view_config(route_name='matakuliah_delete', renderer='json')
def matakuliah_delete(request):
    """DELETE /api/matakuliah/{id} - hapus matakuliah."""
    matakuliah = _get_or_404(request)
    request.dbsession.delete(matakuliah)
    return {
        'success': True,
        'message': f'Matakuliah {matakuliah.kode_mk} berhasil dihapus',
    }
