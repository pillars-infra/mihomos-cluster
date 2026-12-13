import os
import socket
import ssl
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock, mock_open, patch


class ProbeTest(unittest.TestCase):
    def test_safe_failure_categories(self):
        source = Path(__file__).resolve().parents[1] / "files" / "collector.py"
        code = source.read_text().split("while True:")[0]
        namespace = {}
        with patch.dict(os.environ, NODE_NAME="fixture"), patch("builtins.open", mock_open()), \
                patch("ssl.create_default_context"):
            exec(code, namespace)
        for reason, expected in (
            (socket.gaierror("private"), "dns"),
            (TimeoutError("private"), "timeout"),
            (ssl.SSLCertVerificationError("private"), "certificate"),
            (ssl.SSLError("private"), "tls"),
            (ConnectionRefusedError("private"), "refused"),
            (ConnectionResetError("private"), "reset"),
            (OSError("Tunnel connection failed: private"), "tunnel"),
            ("private", "other"),
        ):
            with self.subTest(expected=expected):
                opener = Mock()
                opener.open.side_effect = urllib.error.URLError(reason)
                result = namespace["request"]("https://example.invalid", opener)
                self.assertEqual(result["error"], "URLError")
                self.assertEqual(result["reason"], expected)
                self.assertFalse(result["ok"])
                self.assertNotIn("private", repr(result))
