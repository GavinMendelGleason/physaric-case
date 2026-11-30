from pathlib import Path

from argus_case.headers import (
    HeaderRecord,
    is_internal_email,
    normalize_email,
    normalize_name,
    parse_headers,
    read_header_block,
)

HEADER = """From: Alice Smith <Alice.Smith@ENRON.com>
To: Bob Jones <bob.jones@enron.com>
Cc: Carol <carol@example.com>
Date: Mon, 1 Jan 2001 00:00:00 +0000
Message-ID: <m1@enron.com>
Subject: SECRET SUBJECT
X-Folder: \\Secret Folder
Content-Type: text/plain

BODY_SECRET_SENTINEL
"""


def test_reads_only_header_block(tmp_path: Path):
    p = tmp_path / "msg"
    p.write_text(HEADER)
    raw = read_header_block(p)
    assert b"BODY_SECRET_SENTINEL" not in raw
    assert b"SECRET SUBJECT" not in raw
    assert b"Secret Folder" not in raw
    assert b"Alice.Smith@ENRON.com" in raw


def test_parse_headers_excludes_content_fields(tmp_path: Path):
    p = tmp_path / "msg"
    p.write_text(HEADER)
    rec = parse_headers(p)
    assert isinstance(rec, HeaderRecord)
    assert rec.sender.email == "alice.smith@enron.com"
    assert rec.sender.name == "alice smith"
    assert [r.address.email for r in rec.recipients] == [
        "bob.jones@enron.com",
        "carol@example.com",
    ]
    assert rec.sent_at.year == 2001
    assert "SECRET" not in repr(rec)
    assert "Secret Folder" not in repr(rec)


def test_normalization():
    assert normalize_email(" <MailTo:Alice.Smith@ENRON.com> ") == "alice.smith@enron.com"
    assert normalize_email("IMCEAEX-_O=CAISO_OU=CORPORATE_CN=USER@caiso.com") == ""
    assert normalize_name("Dr. Alice  Smith (Legal)") == "alice smith"
    assert is_internal_email("a@enron.com")
    assert is_internal_email("a@ect.enron.com")
    assert not is_internal_email("a@example.com")
