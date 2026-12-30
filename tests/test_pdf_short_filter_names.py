"""PDFs that use short filter names (/Fl ...) in a content stream get a clear message on pypdf 7."""

import zlib
from pathlib import Path

import pypdf
import pytest
from pypdf.errors import DeprecationError

from anthill.multimodal.reader import _inspect_pdf_structure, _raise_if_outdated_filter_names


def _write_short_filter_pdf(path: Path) -> None:
    content = zlib.compress(b"BT /F1 24 Tf 72 700 Td (Hello short filter) Tj ET")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> "
        b"/Contents 4 0 R >>",
        b"<< /Length %d /Filter /Fl >>\nstream\n" % len(content) + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1,
        xref,
    )
    path.write_bytes(bytes(out))


@pytest.mark.skipif(
    int(pypdf.__version__.split(".")[0]) < 7, reason="pypdf 6 still reads short filter names"
)
def test_short_filter_name_pdf_gets_a_clear_message_naming_the_file(tmp_path):
    source = tmp_path / "old-scanner-export.pdf"
    _write_short_filter_pdf(source)

    with pytest.raises(ValueError, match="outdated PDF format") as raised:
        _inspect_pdf_structure(source)

    assert "old-scanner-export.pdf" in str(raised.value)
    assert "Could not safely inspect" not in str(raised.value)


def test_outdated_filter_message_follows_the_error_chain(tmp_path):
    source = tmp_path / "report.pdf"
    try:
        try:
            raise DeprecationError(
                "The filter name /Fl is deprecated and has been removed in pypdf 7.0.0."
            )
        except DeprecationError as inner:
            raise RuntimeError("decode failed") from inner
    except RuntimeError as outer:
        with pytest.raises(ValueError, match=r"report\.pdf uses an outdated PDF format"):
            _raise_if_outdated_filter_names(outer, source)


def test_other_errors_are_left_to_the_caller(tmp_path):
    _raise_if_outdated_filter_names(DeprecationError("something else"), tmp_path / "a.pdf")
    _raise_if_outdated_filter_names(RuntimeError("filter name"), tmp_path / "a.pdf")
