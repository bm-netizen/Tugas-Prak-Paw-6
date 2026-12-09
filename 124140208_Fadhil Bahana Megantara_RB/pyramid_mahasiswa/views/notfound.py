from pyramid.httpexceptions import HTTPNotFound
from pyramid.view import notfound_view_config


@notfound_view_config(renderer='json')
def notfound_view(request):
    """Semua 404 dikembalikan sebagai JSON.

    Jika view sendiri sudah raise HTTPNotFound dengan pesan JSON
    (mis. 'Matakuliah tidak ditemukan'), pesan itu yang dipakai.
    """
    request.response.status = 404
    exc = request.exception
    if (isinstance(exc, HTTPNotFound)
            and exc.content_type == 'application/json'):
        return exc.json_body
    return {'error': 'Resource tidak ditemukan'}
