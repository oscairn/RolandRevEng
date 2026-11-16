import io
from pathlib import Path
import struct
import sys
import tarfile
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from roland_update_inventory import inventory


def tar_bytes(entries):
    """entries: (name, bytes) for regular files, or (name, (tarfile type,)) for other kinds."""
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w') as archive:
        for name, body in entries:
            info = tarfile.TarInfo(name)
            if isinstance(body, tuple):
                info.type = body[0]
                archive.addfile(info)
            else:
                info.size = len(body)
                archive.addfile(info, io.BytesIO(body))
    return stream.getvalue()


def trailer(name, version):
    return b'Roland ' + name.ljust(9, b'\0') + version.ljust(16, b'\0') + b'Commit:000000000'


def core0(size):
    head = b'App1_Main'.ljust(16, b'\0') + b'----/--/-- --:--' + b'0.010001'.ljust(32, b'\0')
    head += struct.pack('<8I', 0x60060, size, 0x60000000, 0, 0x12345678, 0xb6020001, 0, 0xffffffff)
    return head + bytes(size) + trailer(b'TEST_C0A', b'VER.9.99BLD.0001')


def qspi(first):
    return bytes(32) + b'QSPI' + struct.pack('<III', 32, 32, 3) + first.ljust(16, b'\0') + bytes(64)


def sub():
    return struct.pack('<IIII', 0xf04f0000, 0x20001000, 0x08000101, 0x08000201) + bytes(64) \
        + trailer(b'TEST_SUB', b'VER.1.00-BLD.001')


class InventoryTests(unittest.TestCase):
    def run_on(self, data, suffix):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/f'update{suffix}'
            path.write_bytes(data)
            return inventory(str(path))

    def test_prefixed_sets_identical_groups_and_core0_header(self):
        members = []
        for prefix, first in (('bmc0', b'a.bin'), ('bmc1', b'b.bin'), ('bmc2', b'b.bin')):
            members += [(f'./_tmp/{prefix}_TEST_C0A_up.bin', core0(64)),
                         (f'./_tmp/{prefix}_TEST_C1C_up.bin', qspi(first))]
        report = self.run_on(tar_bytes(members), '_UPA.BIN')
        tar = report['tars'][0]
        self.assertEqual(tar['bmc']['image_sets'], ['bmc0', 'bmc1', 'bmc2'])
        self.assertEqual(tar['bmc']['identical_groups'], [['bmc0'], ['bmc1', 'bmc2']])
        row = tar['members'][0]
        self.assertEqual(row['app1_main']['crypto_control'], '0xb6020001')
        self.assertEqual(row['trailer'][:2], ['Roland TEST_C0A', 'VER.9.99BLD.0001'])
        self.assertEqual(tar['members'][1]['qspi']['first_name'], 'a.bin')

    def test_unprefixed_set_and_microcontroller_vector_table(self):
        members = [('./_tmp/TEST_SUB_up.bin', sub()), ('./_tmp/TEST_C0A_up.bin', core0(64)),
                   ('./_tmp/TEST_C1A_up.bin', bytes(96))]
        tar = self.run_on(tar_bytes(members), '_UPA_up.bin')['tars'][0]
        self.assertEqual(tar['bmc']['image_sets'], ['(unprefixed)'])
        self.assertEqual(tar['bmc']['other_members'], ['./_tmp/TEST_SUB_up.bin'])
        self.assertEqual(tar['members'][0]['vector_table'],
                         {'offset': 4, 'initial_sp': '0x20001000', 'reset': '0x08000101'})

    def test_zip_with_wrapped_script_and_data_tar(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive:
            archive.writestr('pkg/TEST_UPA.BIN', tar_bytes([('./_tmp/bmc0_TEST_C0A_up.bin', core0(8))]))
            archive.writestr('pkg/update_test', b'\x8c\x0d\x04\x09' + bytes(12))
            archive.writestr('pkg/_DATA_TEST', tar_bytes([('_DATA/go.sh', b'#!/bin/sh\n'),
                                                         ('_DATA/link', (tarfile.SYMTYPE,))]))
        report = self.run_on(stream.getvalue(), '.zip')
        kinds = {row['name']: row.get('kind') for row in report['zip_members']}
        self.assertEqual(kinds['pkg/update_test'], 'openpgp-like (first packet: session key)')
        data = [t for t in report['tars'] if t['name'] == 'pkg/_DATA_TEST'][0]
        self.assertEqual(data['shell_scripts'], ['_DATA/go.sh'])
        self.assertEqual(data['member_kinds'], {'file': 1, 'link': 1})

    def test_magic_hits_report_chance_level(self):
        body = bytes(100) + b'\x7fELF' + bytes(100)
        tar = self.run_on(tar_bytes([('./_tmp/TEST_C1A_up.bin', body)]), '_UPA.BIN')['tars'][0]
        hit = tar['members'][0]['magics']['elf']
        self.assertEqual((hit['count'], hit['first']), (1, ['0x64']))
        self.assertLess(hit['expected_by_chance'], 0.001)

    def test_refuses_unsafe_and_nonregular_members(self):
        for entries in ([('../x_C0A_up.bin', b'a')], [('/x_C0A_up.bin', b'a')],
                        [('./_tmp/link', (tarfile.SYMTYPE,))],
                        [('a/X_C1A_up.bin', b'a'), ('b/X_C1A_up.bin', b'b')]):
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                self.run_on(tar_bytes(entries), '_UPA.BIN')


if __name__ == '__main__':
    unittest.main()
