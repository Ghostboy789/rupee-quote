"""Second source: RBI reference-rate archive (EUR), compared with same-day ECB fixes."""
import html
import re
import tempfile

from rupeequote.data import http_get

URL = "https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx"


def parse(page: str) -> dict[str, float]:
    """{'YYYY-MM-DD': INR per EUR} from the archive's result table."""
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))
    return {f"{y}-{m}-{d}": float(v) for d, m, y, v in re.findall(r"\b(\d\d)/(\d\d)/(\d{4}) (\d+\.\d+)", text)}


def fetch(frm: str, to: str) -> dict[str, float]:
    """EUR rows between two dd/mm/yyyy dates (one public form query)."""
    with tempfile.NamedTemporaryFile() as jar:
        page = http_get(URL, jar=jar.name)[0].decode("utf-8", "ignore")
        hidden = re.findall(r'name="(__[A-Z]+)" id="__[A-Z]+" value="([^"]*)"', page)
        form = hidden + [("chkEURO", "on"), ("txtFromDate", frm), ("txtToDate", to), ("btnSubmit", " GO ")]
        return parse(http_get(URL, form=form, jar=jar.name)[0].decode("utf-8", "ignore"))
