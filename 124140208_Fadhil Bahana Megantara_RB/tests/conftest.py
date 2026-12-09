import pytest
import transaction
import webtest
from sqlalchemy import create_engine

from pyramid_mahasiswa import main
from pyramid_mahasiswa.models import get_session_factory, get_tm_session
from pyramid_mahasiswa.models.meta import Base
from pyramid_mahasiswa.scripts.initialize_db import setup_models


@pytest.fixture
def testapp(tmp_path):
    """Aplikasi WebTest dengan database SQLite sementara + data awal."""
    db_url = f"sqlite:///{tmp_path / 'test.sqlite'}"
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)

    with transaction.manager:
        dbsession = get_tm_session(get_session_factory(engine),
                                   transaction.manager)
        setup_models(dbsession)

    app = main({}, **{'sqlalchemy.url': db_url, 'retry.attempts': '1'})
    yield webtest.TestApp(app)
    Base.metadata.drop_all(engine)
    engine.dispose()
