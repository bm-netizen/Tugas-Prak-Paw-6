"""Pengujian singkat endpoint /api/mahasiswa."""


def test_crud_mahasiswa(testapp):
    assert len(testapp.get('/api/mahasiswa').json['mahasiswas']) == 2
    res = testapp.post_json('/api/mahasiswa', {
        'nim': '122140001', 'nama': 'Ahmad', 'jurusan': 'Informatika',
        'tanggal_lahir': '2003-01-02'}, status=201)
    mhs_id = res.json['mahasiswa']['id']
    testapp.put_json(f'/api/mahasiswa/{mhs_id}', {'alamat': 'Lampung'},
                     status=200)
    testapp.delete(f'/api/mahasiswa/{mhs_id}', status=200)
    testapp.get(f'/api/mahasiswa/{mhs_id}', status=404)
    testapp.post_json('/api/mahasiswa', {'nama': 'X'}, status=400)
