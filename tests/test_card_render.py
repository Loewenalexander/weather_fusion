"""Rendert die Lovelace-Karte in einem Headless-Browser über eine große Konfigurationsmatrix.

Schlägt fehl bei JavaScript-Fehlern, "undefined"/"NaN" in der Anzeige oder fehlenden Übersetzungen.
Wird übersprungen, wenn kein Chrome/Chromium gefunden wird.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

CHROME = next((shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "chrome") if shutil.which(n)), None)
PAGE = Path(__file__).parent / "card" / "matrix.html"


@pytest.mark.skipif(CHROME is None, reason="kein Chrome/Chromium gefunden")
def test_card_renders_without_errors():
    cmd = [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
           "--virtual-time-budget=20000", "--dump-dom", PAGE.as_uri()]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout
    m = re.search(r'<pre id="result">(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "Testseite hat kein Ergebnis geliefert"
    res = json.loads(m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
    assert res["checked"] > 1000
    assert res["nerrors"] == 0, res["errors"]
    assert res["nproblems"] == 0, res["problems"]
