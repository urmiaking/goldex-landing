"""Verify customer-facing GoldEx offerings and local static dependencies."""
import json
import io
import tarfile
import tempfile
import pathlib
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

from deploy_goldex import unpack

ROOT = pathlib.Path(__file__).resolve().parents[1] / "wwwroot"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []
        self.ids = []
        self.anchors = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        for key in ("src", "href", "data-theme-light", "data-theme-dark"):
            value = attrs.get(key, "")
            if value.startswith("#"):
                if len(value) > 1:
                    self.anchors.append(value[1:])
            elif value and not value.startswith(("http:", "https:", "tel:", "mailto:", "data:")):
                self.references.append(value)


def section(source, id):
    return re.search(r'<section\b[^>]*\bid="' + id + r'"[^>]*>.*?</section>', source, re.S).group()


def verify():
    source = (ROOT / "index.html").read_text(encoding="utf-8")
    page = Page()
    page.feed(source)
    for reference in page.references:
        target = ROOT / unquote(urlsplit(reference).path)
        assert target.is_file(), "Missing local asset: " + reference
    assert len(page.ids) == len(set(page.ids)), "Duplicate HTML IDs"
    assert set(page.anchors) <= set(page.ids), "Broken anchor: " + str(set(page.anchors) - set(page.ids))
    editions = section(source, "pricing")
    assert editions.count('<article class="sales-plan') == 3
    for text in ("Basic", "Pro", "Ultimate", "گلدکس پایه", "گلدکس حرفه‌ای", "گلدکس کامل", "فروش اقساطی (در حال آماده‌سازی)"):
        assert text in editions, "Missing edition: " + text
    mini = section(source, "mini")
    for text in ("Free", "Pro", "بدون حساب کاربری", "تاریخچه محاسبات", "پشتیبان‌گیری و بازیابی فاکتورها", "https://karat.goldexsoft.ir/"):
        assert text in mini, "Missing Mini offering: " + text
    assert "سینی هوشمند" not in mini and "ویترین آنلاین" not in mini
    modules = section(source, "modules")
    for text in ("ویترین آنلاین", "سینی هوشمند", "دستیار هوش مصنوعی", "کالکشن"):
        assert text in modules, "Missing module: " + text
    for text in ("دفتر معاملات آب‌شده", "مانده آنلاین مشتری", "رسید اختصاصی"):
        assert text in section(source, "features")
    for text in ("https://demo.goldexsoft.ir/Account/Demo", "https://t.me/masoud_98pv", "tel:09905492104"):
        assert text in section(source, "activation-guide"), "Missing contact action: " + text
    for stale in ("۹٬۹۹۹٬۰۰۰", "۲۰٬۰۰۰٬۰۰۰", "۱۷۹٬۰۰۰٬۰۰۰", "۱۲۹٬۰۰۰٬۰۰۰", "۵۰٬۰۰۰٬۰۰۰", "گلدکس سرور محلی", "۱۰۰٪ آفلاین", "Online SaaS", "مشخصات حساب بانکی", "واریز فیش"):
        assert stale not in source, "Stale public offer: " + stale
    assert not re.search(r"م[ؤو]دیان|taxpayer|moadian", source, re.I)
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', source, re.S).group(1))
    for item in graph["@graph"]:
        assert "offers" not in item, "Do not publish fixed price metadata"
    assert 'id="ticker"' not in source and "js/ticker.js" not in source and "ticker-strip" not in source
    assert "index.html#pricing" in (ROOT / "pricing.html").read_text(encoding="utf-8")
    # Mirror the deployment archive before it is uploaded to the server.
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w:gz") as archive:
        release = json.dumps({"revision": "a" * 40}).encode()
        entry = tarfile.TarInfo("release.json")
        entry.size = len(release)
        archive.addfile(entry, io.BytesIO(release))
        archive.add(ROOT, arcname="wwwroot")
    with tempfile.TemporaryDirectory() as destination:
        revision, digest = unpack(payload.getvalue(), pathlib.Path(destination))
        assert revision == "a" * 40
    print("GoldEx products, modules, Mini Free/Pro, no public prices, contacts, SEO and local links verified")


if __name__ == "__main__":
    verify()
