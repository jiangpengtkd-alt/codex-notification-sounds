"""Play a local notification sound for a supported Codex CLI event."""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import wave
from pathlib import Path

SOUNDS = Path(__file__).resolve().parent / "sounds"
DEFAULT_MAC_SOUND = Path("/System/Library/Sounds/Glass.aiff")


def is_completion(raw: str) -> bool:
    try:
        event = json.loads(raw)
    except (TypeError, ValueError, RecursionError):
        return False
    return isinstance(event, dict) and event.get("type") == "agent-turn-complete"


def pcm_waves(directory: Path) -> list[Path]:
    result = []
    for path in sorted(directory.iterdir(), key=lambda p: p.name.lower()) if directory.is_dir() else ():
        if path.suffix.lower() != ".wav" or not path.is_file():
            continue
        try:
            with wave.open(str(path), "rb") as audio:
                if audio.getnframes() > 0 and audio.getcomptype() == "NONE":
                    result.append(path)
        except (EOFError, OSError, ValueError, wave.Error):
            continue
    return result


def play_sound(path: Path | None, platform: str) -> None:
    if platform == "win32":
        import winsound

        if path is None:
            winsound.MessageBeep()
        else:
            winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_NODEFAULT)
    elif platform == "darwin":
        target = path or DEFAULT_MAC_SOUND
        subprocess.run(
            ["/usr/bin/afplay", str(target)],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=15,
        )
    else:
        raise RuntimeError("Only Windows and macOS are supported.")


def notify(sounds: Path = SOUNDS, platform: str | None = None, dry_run: bool = False) -> int:
    platform = platform or sys.platform
    if platform not in ("win32", "darwin"):
        print("Only Windows and macOS are supported.", file=sys.stderr)
        return 1
    candidates = pcm_waves(sounds)
    choice = random.choice(candidates) if candidates else None
    if dry_run:
        print(choice.name if choice is not None else "(system default)")
        return 0
    try:
        play_sound(choice, platform)
    except (OSError, RuntimeError, subprocess.SubprocessError):
        if choice is not None:
            try:
                play_sound(None, platform)
                return 0
            except (OSError, RuntimeError, subprocess.SubprocessError):
                pass
        print("No notification sound could be played.", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", nargs="?", help="Codex notification payload")
    parser.add_argument("--preview", action="store_true", help="Play a test sound without Codex.")
    parser.add_argument("--dry-run", action="store_true", help="Show the sound choice without playing it.")
    args = parser.parse_args(argv)
    if not args.preview and not is_completion(args.event):
        return 0
    return notify(dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
