#!/usr/bin/env python3
"""Identify the supported local DOL, or prepare its variant-specific symbols."""

import hashlib
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gcn-recomp' / 'recomp'))
from dol import DiscImage  # noqa: E402


BASE_SHA1 = 'e389e50357d4a5076ab3d38672204658f411123d'
PLUS_SHA1 = '3cd4cbfa6c9a7d4b95dd66028f14f26d23f6f304'
SUPPORTED = {BASE_SHA1, PLUS_SHA1}


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def identify(image_path):
    image = DiscImage(image_path)
    header = image.read(0, 0x440)
    if header[:6] != b'GM4E01':
        raise ValueError(f'{image_path}: expected GM4E01, found {header[:6]!r}')
    offset = struct.unpack_from('>I', header, 0x420)[0]
    dol_header = image.read(offset, 0x100)
    offsets = struct.unpack_from('>18I', dol_header)
    sizes = struct.unpack_from('>18I', dol_header, 0x90)
    size = max(o + s for o, s in zip(offsets, sizes) if s)
    digest = sha1(image.read(offset, size))
    if digest not in SUPPORTED:
        raise ValueError(f'{image_path}: unsupported main.dol SHA-1 {digest}')
    return digest


def fixup(source, target):
    digest = sha1(Path(source).read_bytes())
    if digest not in SUPPORTED:
        raise ValueError(f'{source}: unsupported main.dol SHA-1 {digest}')
    shutil.copyfile(source, target)
    symbols = Path(f'{target}.syms')
    entries = Path(f'{target}.entries')
    if digest == PLUS_SHA1:
        shutil.copyfile(Path(__file__).resolve().parents[1] / 'analysis' / 'plus_symbols.txt', symbols)
        shutil.copyfile(Path(__file__).resolve().parents[1] / 'analysis' / 'plus_entries.txt', entries)
    else:
        symbols.unlink(missing_ok=True)
        entries.unlink(missing_ok=True)


def main():
    try:
        if sys.argv[1] == 'identify' and len(sys.argv) == 3:
            print(identify(sys.argv[2]))
        elif len(sys.argv) == 4:
            fixup(sys.argv[1], sys.argv[2])
        else:
            raise ValueError('usage: variant_dol.py identify <image> | <dol> <out.dol> <image>')
    except (OSError, ValueError, struct.error) as error:
        sys.exit(f'error: {error}')


if __name__ == '__main__':
    main()
