from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from check_citations import missing


class CitationCheckTests(unittest.TestCase):
    def test_reports_missing_paths_and_links_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'docs').mkdir()
            (root / '.gitignore').write_text('/evidence/*\n!/evidence/README.md\n')
            (root / 'tools').mkdir()
            (root / 'tools' / 'real_study.py').write_text('')
            (root / 'docs' / 'other.md').write_text('')
            (root / 'docs' / 'study.md').write_text(
                'Run `tools/real_study.py` and `tools/confirm.py`.\n'
                'See [other](other.md), [gone](gone.md#part) and [web](https://example.org/x.md).\n'
                'Placeholders `tools/<name>.py` and corpus `local/zen_arm64` are not checked.\n'
                'Attribute form `tools/real_study.study` resolves to the module.\n'
                'Ignored output `evidence/analysis.json` is local; `evidence/README.md` is not.\n')
            self.assertEqual(missing(root, [root / 'docs' / 'study.md']),
                             [('docs/study.md', 'evidence/README.md'), ('docs/study.md', 'gone.md'),
                              ('docs/study.md', 'tools/confirm.py')])

    def test_repository_docs_cite_only_existing_files(self):
        self.assertEqual(missing(ROOT), [])


if __name__ == '__main__':
    unittest.main()
