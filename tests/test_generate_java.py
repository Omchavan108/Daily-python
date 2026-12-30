import io
import os
import urllib.error
import unittest
from unittest.mock import patch

with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
    from scripts import generate_java


class PostJsonTests(unittest.TestCase):
    @patch("scripts.generate_java.time.sleep")
    @patch("scripts.generate_java.urllib.request.urlopen")
    def test_retries_service_unavailable(self, urlopen, sleep):
        response = io.BytesIO(b'{"ok": true}')
        urlopen.side_effect = [
            urllib.error.HTTPError("https://example.com", 503, "Unavailable", {}, None),
            response,
        ]

        result = generate_java.post_json("https://example.com", {})

        self.assertEqual(result, {"ok": True})
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(1)

    @patch("scripts.generate_java.time.sleep")
    @patch("scripts.generate_java.urllib.request.urlopen")
    def test_does_not_retry_non_transient_http_error(self, urlopen, sleep):
        error = urllib.error.HTTPError("https://example.com", 400, "Bad Request", {}, None)
        urlopen.side_effect = error

        with self.assertRaises(urllib.error.HTTPError):
            generate_java.post_json("https://example.com", {})

        urlopen.assert_called_once()
        sleep.assert_not_called()

    @patch("scripts.generate_java.time.sleep")
    @patch("scripts.generate_java.urllib.request.urlopen")
    def test_stops_after_retry_limit(self, urlopen, sleep):
        urlopen.side_effect = urllib.error.HTTPError(
            "https://example.com", 503, "Unavailable", {}, None
        )

        with self.assertRaises(urllib.error.HTTPError):
            generate_java.post_json("https://example.com", {})

        self.assertEqual(urlopen.call_count, generate_java.MAX_RETRIES + 1)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [1, 2, 4])


if __name__ == "__main__":
    unittest.main()
