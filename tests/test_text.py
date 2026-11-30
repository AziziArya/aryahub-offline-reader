from app.utils.chunking import make_chunks, split_sentences
from app.utils.text_normalize import NormalizeOptions, normalize_text


def test_empty():
    assert normalize_text("") == "" and make_chunks("") == []


def test_dehyphenation_and_ligatures():
    assert normalize_text("The inter-\nnational \ufb01nal") == "The international final"


def test_keeps_real_hyphen_without_linebreak():
    assert "well-known" in normalize_text("a well-known fact")


def test_page_numbers_and_lone_number():
    assert normalize_text("Hello world.\n12\nNext line.") == "Hello world. Next line."
    assert normalize_text("42") == "42"          # a lone number is content


def test_repeated_headers_removed():
    body = "\n".join(f"Journal of Tests {i}\nSentence number {i} is here and continues for a while." for i in range(1, 6))
    out = normalize_text(body)
    assert "Journal of Tests" not in out and "Sentence number 3" in out


def test_options_can_disable():
    assert normalize_text("inter-\nnational", NormalizeOptions(dehyphenate=False)) == "inter- national"
    assert normalize_text("a\n7\nb", NormalizeOptions(strip_page_numbers=False)).count("7") == 1


def test_unicode_quotes_dashes():
    assert normalize_text("\u201cHi\u201d 10\u201320") == '"Hi" 10 to 20'


def test_abbreviations_not_split():
    s = split_sentences("Dr. Smith met Prof. Jones, e.g. at Fig. 3. Then they left.")
    assert len(s) == 2


def test_chunk_limits_and_pauses():
    text = " ".join(f"This is sentence number {i} of a long paragraph." for i in range(40))
    ch = make_chunks(text, max_chars=300, first_max_chars=120)
    assert len(ch) > 3 and len(ch[0].text) <= 120 and all(len(c.text) <= 300 for c in ch)
    assert ch[-1].pause_ms > ch[0].pause_ms


def test_paragraphs_become_separate_chunks():
    assert len(make_chunks("First paragraph.\n\nSecond paragraph.")) == 2


def test_very_long_sentence_is_split():
    ch = make_chunks("word " * 400)
    assert all(len(c.text) <= 320 for c in ch) and len(ch) > 3
