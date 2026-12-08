"""Offline checks for the Commons rights rules. Run: python3 tools/tests/test_commons.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from commons import rights_commons  # noqa: E402
from library import in_auto_pool  # noqa: E402


def page(**ext):
    return {"title": "File:Test plate.jpg", "imageinfo": [{
        "descriptionurl": "https://commons.wikimedia.org/wiki/File:Test_plate.jpg",
        "url": "https://upload.wikimedia.org/x.jpg", "width": 3000, "height": 2000,
        "extmetadata": {k: {"value": v} for k, v in ext.items()}}]}


def refused(p):
    try:
        rights_commons(p)
    except ValueError:
        return True
    return False


pd = rights_commons(page(License="pd", LicenseShortName="Public domain", Copyrighted="False",
                         Artist='<a href="x">Basilius Besler</a>', Credit="Hortus Eystettensis"))
assert pd["license"] == "PDM-1.0" and "Basilius Besler" in pd["attribution"], pd

by = rights_commons(page(License="cc-by-4.0", LicenseShortName="CC BY 4.0",
                         LicenseUrl="https://creativecommons.org/licenses/by/4.0", Artist="A. Person",
                         AttributionRequired="true"))
assert by["license"] == "CC-BY-4.0" and "CC BY 4.0" in by["attribution"] and in_auto_pool(by)

sa = rights_commons(page(License="cc-by-sa-3.0", LicenseShortName="CC BY-SA 3.0",
                         LicenseUrl="https://creativecommons.org/licenses/by-sa/3.0", Artist="B. Person"))
assert sa["license"] == "CC-BY-SA-3.0" and not in_auto_pool(sa)

assert refused(page(License="cc-by-nc-4.0", Artist="x"))                       # non-commercial
assert refused(page(License="cc-by-3.0-de", Artist="x", LicenseUrl="u"))       # ported
assert refused(page(License="pd", Copyrighted="True"))                         # contradictory
assert refused(page(License="pd", Copyrighted="False", Restrictions="trademarked"))
assert refused(page(License="cc-by-4.0", LicenseUrl="u"))                      # no author
assert refused(page(License="", Artist="x"))                                   # no license
assert refused(page(License="cc0", NonFree="true"))
print("commons rights rules: ok")
