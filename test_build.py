import json
from pathlib import Path
import tempfile
import unittest
from build import build, validate
from import_msx import read


class Catalogue(unittest.TestCase):
    def test_every_lookup(self):
        rows = read(Path('data/catalogue.csv'))
        self.assertTrue(rows)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root)
            api = root/'api/v1'
            self.assertEqual(rows, json.loads((api/'database.json').read_bytes()))
            for r in rows:
                self.assertEqual(r, json.loads((api/'sha1'/(r['sha1']+'.json')).read_bytes()))
                self.assertIn(r, json.loads((api/'software'/(r['id']+'.json')).read_bytes()))

    def test_identifiers(self):
        row = read(Path('data/catalogue.csv'))[0]
        for bad in [dict(row, id='../'), dict(row, sha1='x'), dict(row)]:
            with self.assertRaises(ValueError):
                validate([row, bad])
        validate([row, dict(row, dump='AD999999', sha1='0'*40)])
