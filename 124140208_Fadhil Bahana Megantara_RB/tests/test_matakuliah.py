"""Pengujian endpoint /api/matakuliah."""

BASE = '/api/matakuliah'
VALID = {'kode_mk': 'IF3150', 'nama_mk': 'Kecerdasan Buatan',
         'sks': 3, 'semester': 5}


def test_list_matakuliah(testapp):
    res = testapp.get(BASE, status=200)
    assert len(res.json['matakuliahs']) == 4


def test_detail_matakuliah(testapp):
    res = testapp.get(f'{BASE}/1', status=200)
    assert res.json['matakuliah']['kode_mk'] == 'IF2110'


def test_detail_tidak_ada_404(testapp):
    res = testapp.get(f'{BASE}/999', status=404)
    assert 'error' in res.json


def test_tambah_matakuliah(testapp):
    res = testapp.post_json(BASE, VALID, status=201)
    assert res.json['matakuliah']['id'] is not None
    assert len(testapp.get(BASE).json['matakuliahs']) == 5


def test_tambah_tidak_lengkap_400(testapp):
    res = testapp.post_json(BASE, {'nama_mk': 'X'}, status=400)
    assert 'kode_mk' in res.json['error']


def test_tambah_sks_tidak_valid_400(testapp):
    for sks in (0, -2, 'tiga', True):
        testapp.post_json(BASE, {**VALID, 'sks': sks}, status=400)


def test_tambah_kode_duplikat_400(testapp):
    testapp.post_json(BASE, {**VALID, 'kode_mk': 'IF2110'}, status=400)


def test_update_matakuliah(testapp):
    res = testapp.put_json(f'{BASE}/2', {'sks': 4}, status=200)
    assert res.json['matakuliah']['sks'] == 4
    assert testapp.get(f'{BASE}/2').json['matakuliah']['sks'] == 4


def test_update_tidak_ada_404(testapp):
    testapp.put_json(f'{BASE}/999', {'sks': 4}, status=404)


def test_delete_matakuliah(testapp):
    testapp.delete(f'{BASE}/1', status=200)
    testapp.get(f'{BASE}/1', status=404)
    testapp.delete(f'{BASE}/1', status=404)
