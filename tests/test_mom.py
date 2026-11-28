import json
import tempfile
import unittest
from pathlib import Path
from mom import MAGIC, replace_text, read_project

class TextTests(unittest.TestCase):
    def test_targeted_edit(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d)/'a.mvm', Path(d)/'b.mvm'
            original = {'version':2,'scenes':[{'layers':[{'text':'old','x':84}]}]}
            a.write_bytes(MAGIC+json.dumps(original).encode())
            replace_text(a,b,1,1,'new "text"')
            self.assertEqual(read_project(a)[1], original)
            original['scenes'][0]['layers'][0]['text']='new "text"'
            self.assertEqual(read_project(b)[1],original)
            with self.assertRaises(FileExistsError): replace_text(a,b,1,1,'again')
    def test_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.mvm',Path(d)/'b.mvm'
            a.write_bytes(MAGIC+json.dumps({'version':2,'scenes':[{'layers':[{'text':'old'},{'text':'old'}]}]}).encode())
            with self.assertRaises(ValueError): replace_text(a,b,1,1,'new')
            self.assertFalse(b.exists())
