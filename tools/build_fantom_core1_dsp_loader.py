"""Build the bmc0 CORE1 DSP program readback/loader diagnostic; never opens a device.

The bounded ROM reader (build_fantom_core1_rom_reader.py) with three more requests:
READ through stock ReadDspProg, WRITE and RESTORE through stock StackWriteDspProg.
Same trampoline, data cells and ITCM placement; the code reservation grows to 2 KiB.
"""
import argparse
import copy
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

import build_fantom_core1_rom_reader as reader
from build_fantom_core1_marker import STOCK_UPA_SHA, digest, read_upa

SOURCE = Path(__file__).with_name('fantom_core1_dsp_loader.s')
CODE_SIZE = 0x800
LABEL = 'DSP LOADER bmc0 CORE1'


def assemble(defsyms=()):
    return reader.assemble(SOURCE, CODE_SIZE, defsyms)


def check_placement(core):
    """The code range must lie in checked zero padding that no scatter record reads or fills."""
    from fantom_rom_dump_preflight import report
    checked = report(core)
    end = reader.CODE + CODE_SIZE
    if not checked['candidate_address'] <= reader.CODE < end <= 0x01100000 + core.eram_offset:
        raise ValueError('Loader code overlaps protected initialization data')
    for record in core.scatter():
        if record['destination'] < end and record['destination'] + record['length'] > reader.CODE:
            raise ValueError('A scatter record writes the loader code range')
        if record['handler'] == 0x61000098 and record['source'] < end and record['source'] + record['length'] > reader.CODE:
            raise ValueError('A scatter copy reads the loader code range')


def build(stock, passphrase_file, output):
    from build_fantom_core1_flash_kit import write_kit
    from core1 import Core1
    raw = stock.read_bytes()
    if digest(raw) != STOCK_UPA_SHA:
        raise ValueError('Expected pinned stock Fantom-07 1.08 UPA')
    members = read_upa(raw)
    with tempfile.TemporaryDirectory(prefix='fantom-loader-preflight-') as tmp:
        path = Path(tmp) / 'stock-c1a.bin'
        path.write_bytes(members[1][1])
        check_placement(Core1(path))
    entry, code, symbols = assemble()
    patched = reader.patch_c1a(members[1][1], entry, code, CODE_SIZE)
    result = io.BytesIO()
    with tarfile.open(fileobj=result, mode='w', format=tarfile.GNU_FORMAT) as archive:
        for index, (member, data) in enumerate(members):
            archive.addfile(copy.copy(member), io.BytesIO(patched if index == 1 else data))
    candidate = result.getvalue()
    if [old != new for (_, old), (_, new) in zip(members, read_upa(candidate))] != [False, True] + [False] * 4:
        raise ValueError('Wrong UPA changed-member set')
    kit = write_kit(candidate, raw, passphrase_file, output, LABEL,
                    SOURCE.with_name('fantom_core1_dsp_loader_README.txt'))
    metadata = dict(source_sha256=digest(SOURCE.read_bytes()), upa_sha256=digest(candidate),
                    c1a_sha256=digest(patched), stock_upa_sha256=STOCK_UPA_SHA,
                    code_address=reader.CODE, reserved_code_bytes=CODE_SIZE, code_bytes=len(code),
                    symbols=symbols, hardware_tested=False,
                    limits=['Interrupts are masked only around each driver call; another core or DMA '
                            'owner is not locked out.',
                            'WRITE is limited to DSP0 bytes below the stock boot program length; '
                            'RESTORE rewrites exactly that range from the CORE1 image.',
                            'The DSP keeps running while its program is rewritten.'])
    (output / 'loader-manifest.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return kit, metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', type=Path, required=True)
    parser.add_argument('--passphrase-file', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        _, metadata = build(args.stock, args.passphrase_file, args.output)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
