import re

import pytest


@pytest.mark.parametrize("path", ["/", "/dashboard"])
def test_pages_start_with_the_splash_and_never_repeat_it(client, path):
    page = client.get(path).text
    # Tuż za <body>: strona nie mignie przed ekranem startowym. Jedyna wzmianka: odświeżanie danych go nie wywołuje.
    assert '<body>\n<script src="/static/splash.js"></script>\n' in page
    assert page.count("splash") == 1


def test_splash_is_short_and_shown_once_per_tab(client):
    js = client.get("/static/splash.js").text
    assert "sessionStorage.setItem(KEY" in js
    assert "prefers-reduced-motion: reduce" in js
    # Znika przez sam CSS, najpóźniej po 0,9 s, także gdy skrypt strony się wywróci.
    duration, delay = map(float, re.search(r"animation: splash-out ([\d.]+)s ([\d.]+)s \S+ both", js).groups())
    assert duration + delay <= 0.9
    assert re.search(r"@keyframes splash-out \{ to \{[^}]*visibility: hidden", js)


def test_studio_mark(client):
    mark = client.get("/static/studio.svg")
    assert mark.headers["content-type"].startswith("image/svg+xml")
    assert 'id="mark"' in mark.text
    for path in ("/", "/static/splash.js"):
        assert "/static/studio.svg#mark" in client.get(path).text
