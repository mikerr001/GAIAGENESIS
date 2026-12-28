import threading
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError

from gaiagenesis.app.web import Handler
from gaiagenesis.projects.store import ProjectStore


def test_home_links_to_optional_cad_workbench_and_route_is_explicit(tmp_path):
    handler = type(
        "CadRouteTestHandler",
        (Handler,),
        {"store": ProjectStore(tmp_path / "projects"), "data_root": tmp_path},
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(base + "/", timeout=3) as response:
            html = response.read().decode("utf-8")
        assert 'href="/cad/"' in html

        try:
            with urlopen(base + "/cad/", timeout=3) as response:
                status = response.status
                content = response.read()
        except HTTPError as error:
            status = error.code
            content = error.read()

        assert status in {200, 503}
        if status == 503:
            assert b"CAD workbench not built" in content
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
