from rupeequote import crosscheck

PAGE = """<table><tr><th>Date</th><th>EUR (INR / 1 EUR)</th></tr>
<tr><td>21/12/2026</td><td>98.6689</td></tr><tr><td>18/12/2026</td>
<td>99.2022</td></tr></table><p>Website last updated date: Dec 22, 2026</p>"""


def test_parse_rows():
    assert crosscheck.parse(PAGE) == {"2026-12-21": 98.6689, "2026-12-18": 99.2022}
    assert crosscheck.parse("<p>No Reference Rate Found.</p>") == {}
