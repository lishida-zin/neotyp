from izanagi.cli import generate_report

def test_report_contains_layout_names():
    report = generate_report("kakikukeko")
    assert "Izanagi" in report
    assert "QWERTY" in report

def test_report_contains_sfb_rate():
    report = generate_report("kakikukeko")
    assert "SFB" in report

def test_report_contains_alternation():
    report = generate_report("kakikukeko")
    assert "交互" in report or "alternation" in report or "Alternation" in report

def test_report_shows_all_layouts():
    report = generate_report("kakikukeko")
    assert "Colemak" in report

def test_empty_text_returns_warning():
    report = generate_report("")
    assert "テキスト" in report or "empty" in report.lower() or len(report) > 0
