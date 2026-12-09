import datetime

from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

from ..models import Mahasiswa


def _parse_tanggal(value):
    """Mengubah string 'YYYY-MM-DD' menjadi date; None jika kosong."""
    if not value:
        return None
    return datetime.datetime.strptime(value, '%Y-%m-%d').date()


def _get_or_404(request):
    mhs_id = request.matchdict['id']
    mahasiswa = None
    if mhs_id.isdigit():
        mahasiswa = request.dbsession.get(Mahasiswa, int(mhs_id))
    if mahasiswa is None:
        raise HTTPNotFound(json_body={'error': 'Mahasiswa tidak ditemukan'})
    return mahasiswa


@view_config(route_name='mahasiswa_list', renderer='json')
def mahasiswa_list(request):
    """GET /api/mahasiswa - daftar semua mahasiswa."""
    rows = request.dbsession.query(Mahasiswa).order_by(Mahasiswa.id).all()
    return {'mahasiswas': [m.to_dict() for m in rows]}


@view_config(route_name='mahasiswa_detail', renderer='json')
def mahasiswa_detail(request):
    """GET /api/mahasiswa/{id} - detail satu mahasiswa."""
    return {'mahasiswa': _get_or_404(request).to_dict()}


@view_config(route_name='mahasiswa_add', renderer='json')
def mahasiswa_add(request):
    """POST /api/mahasiswa - tambah mahasiswa baru."""
    try:
        data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Body harus berupa JSON'})

    missing = [f for f in ('nim', 'nama', 'jurusan') if not data.get(f)]
    if missing:
        return HTTPBadRequest(json_body={
            'error': f"Field wajib tidak ada: {', '.join(missing)}"})

    if request.dbsession.query(Mahasiswa).filter_by(
            nim=data['nim']).first():
        return HTTPBadRequest(json_body={'error': 'NIM sudah terdaftar'})

    try:
        tanggal_lahir = _parse_tanggal(data.get('tanggal_lahir'))
    except ValueError:
        return HTTPBadRequest(json_body={
            'error': 'Format tanggal_lahir harus YYYY-MM-DD'})

    mahasiswa = Mahasiswa(
        nim=data['nim'],
        nama=data['nama'],
        jurusan=data['jurusan'],
        tanggal_lahir=tanggal_lahir,
        alamat=data.get('alamat'),
    )
    request.dbsession.add(mahasiswa)
    request.dbsession.flush()  # agar id langsung terisi
    request.response.status = 201
    return {'success': True, 'mahasiswa': mahasiswa.to_dict()}


@view_config(route_name='mahasiswa_update', renderer='json')
def mahasiswa_update(request):
    """PUT /api/mahasiswa/{id} - ubah data mahasiswa."""
    mahasiswa = _get_or_404(request)
    try:
        data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Body harus berupa JSON'})

    for field in ('nim', 'nama', 'jurusan', 'alamat'):
        if field in data:
            setattr(mahasiswa, field, data[field])
    if 'tanggal_lahir' in data:
        try:
            mahasiswa.tanggal_lahir = _parse_tanggal(data['tanggal_lahir'])
        except ValueError:
            return HTTPBadRequest(json_body={
                'error': 'Format tanggal_lahir harus YYYY-MM-DD'})

    return {'success': True, 'mahasiswa': mahasiswa.to_dict()}


@view_config(route_name='mahasiswa_delete', renderer='json')
def mahasiswa_delete(request):
    """DELETE /api/mahasiswa/{id} - hapus mahasiswa."""
    mahasiswa = _get_or_404(request)
    request.dbsession.delete(mahasiswa)
    return {'success': True,
            'message': f'Mahasiswa dengan id {mahasiswa.id} berhasil dihapus'}
