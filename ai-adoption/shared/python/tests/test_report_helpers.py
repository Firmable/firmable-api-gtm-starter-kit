from firmable_client.report import Raw, badge, bullet_list, card, details_json, note


def test_badge_escapes_text_and_tone():
    out = badge("<ok>", 'good" onclick="x')
    assert "t-good&quot; onclick=&quot;x" in out
    assert "&lt;ok&gt;" in out


def test_bullet_list_empty_and_escaping():
    assert bullet_list([]) == ""
    out = bullet_list(["<b>hi</b>", Raw("<em>safe</em>")])
    assert "<li>&lt;b&gt;hi&lt;/b&gt;</li>" in out
    assert "<li><em>safe</em></li>" in out


def test_details_json_escapes_summary_and_payload():
    out = details_json("<raw>", {"k": "<script>alert(1)</script>"})
    assert "<summary>&lt;raw&gt;</summary>" in out
    assert "<script>" not in out
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in out


def test_note_escapes_tone_and_keeps_html_body():
    out = note("<strong>Heads up</strong>", "bad")
    assert 'class="note t-bad"' in out
    assert "<strong>Heads up</strong>" in out


def test_card_escapes_title_and_subtitle():
    out = card("Acme <Corp>", badge("OK", "good"), "<p>L</p>", "<p>R</p>", sub="<sub1>")
    assert "<h3>Acme &lt;Corp&gt;</h3>" in out
    assert '<div class="muted">&lt;sub1&gt;</div>' in out
    assert "<p>L</p>" in out and "<p>R</p>" in out
