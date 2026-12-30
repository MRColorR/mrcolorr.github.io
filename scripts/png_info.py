"""Validate the PNG signature, dimensions and IHDR checksum (stdlib only)."""
import struct
import zlib


def png_dimensions(path):
    with path.open("rb") as png:
        header = png.read(33)
    if len(header) != 33 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[8:16] != b"\x00\x00\x00\x0dIHDR":
        raise ValueError("Invalid PNG header")
    if zlib.crc32(header[12:29]) != struct.unpack(">I", header[29:33])[0]:
        raise ValueError("Invalid PNG IHDR checksum")
    return struct.unpack(">II", header[16:24])
