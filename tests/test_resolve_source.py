import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from resolve_source import resolve


class ResolveSourceTests(unittest.TestCase):
    def test_updates_holidays_and_preserves_the_other_pins(self):
        release = {"info": {"version": "0.110"}, "releases": {"0.110": [{"yanked": False}]}}
        with tempfile.TemporaryDirectory() as directory:
            requirements = Path(directory) / "requirements.txt"
            other_pins = b"Babel==2.19.0\r\npython-dateutil==4.0.0\r\ntzdata==2026.6\r\n"
            requirements.write_bytes(b"holidays==0.109\r\n" + other_pins)
            with patch("resolve_source.urllib.request.urlopen", return_value=io.BytesIO(json.dumps(release).encode())):
                resolve(requirements)
            self.assertEqual(requirements.read_bytes(), b"holidays==0.110\r\n" + other_pins)
