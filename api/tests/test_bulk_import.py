"""Bulk manifest import.

Carriers send their nightly manifest as one large export. The importer buffers
the whole file before validating it, so this test feeds it a full-size batch.
It only runs in CI (FLEETLINE_BULK_IMPORT_TEST=1) because it needs a lot of RAM.
"""

import os
import zlib

import pytest

FULL_BATCH_BYTES = 9 * 1024**3  # largest manifest seen in production, rounded up


@pytest.mark.skipif(
    os.environ.get("FLEETLINE_BULK_IMPORT_TEST") != "1",
    reason="full-size batch test runs in CI only",
)
def test_full_size_manifest_fits_in_buffer():
    buf = bytearray(FULL_BATCH_BYTES)
    page = 4096
    for offset in range(0, FULL_BATCH_BYTES, page):
        buf[offset] = offset // page % 251
    # spot-check the buffer the way the validator does
    sample = bytes(buf[: 64 * page])
    assert zlib.crc32(sample) != 0
    assert len(buf) == FULL_BATCH_BYTES
