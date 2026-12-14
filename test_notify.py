import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import notify


class NotifyTests(unittest.TestCase):
    def test_only_completion_events(self):
        self.assertTrue(notify.is_completion('{"type":"agent-turn-complete","unused":"ignored"}'))
        for item in ('{"type":"approval-requested"}', 'no json', '[]', 'null', None):
            self.assertFalse(notify.is_completion(item))

    def test_missing_or_invalid_audio_defaults(self):
        with tempfile.TemporaryDirectory() as temp, patch("notify.play_sound") as play:
            root = Path(temp)
            (root / "broken.wav").write_text("invalid")
            (root / "example.mp3").write_text("invalid")
            self.assertEqual(notify.notify(root, "win32"), 0)
            play.assert_called_once_with(None, "win32")

    def test_custom_wav_and_fallback(self):
        with tempfile.TemporaryDirectory() as temp, patch("notify.play_sound") as play:
            root = Path(temp)
            song = root / "custom tone.WAV"
            with wave.open(str(song), "wb") as writer:
                writer.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                writer.writeframes(b"\x00\x00" * 16)
            self.assertEqual(notify.pcm_waves(root), [song])
            play.side_effect = [RuntimeError(), None]
            self.assertEqual(notify.notify(root, "darwin"), 0)
            self.assertEqual(play.call_args_list[0].args, (song, "darwin"))
            self.assertEqual(play.call_args_list[1].args, (None, "darwin"))

    @patch("notify.subprocess.run")
    def test_mac_uses_os_player_without_shell(self, run):
        path = Path("/example/a tone.wav")
        notify.play_sound(path, "darwin")
        self.assertEqual(run.call_args.args[0], ["/usr/bin/afplay", str(path)])
        self.assertNotIn("shell", run.call_args.kwargs)

    @patch("notify.notify")
    def test_cli_notification_parser(self, play):
        play.return_value = 0
        self.assertEqual(notify.main(['{"type":"agent-turn-complete"}', '--dry-run']), 0)
        play.assert_called_once_with(dry_run=True)
        self.assertEqual(notify.main(['{"type":"other"}']), 0)
        self.assertEqual(play.call_count, 1)
