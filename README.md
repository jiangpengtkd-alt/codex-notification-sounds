# Codex Notification Sounds for macOS and Windows

A small, unofficial custom sound helper for the Codex CLI. It listens for the CLI's `agent-turn-complete` notification: the end of an agent turn, not a guarantee that a longer task succeeded.

## Set up once

1. Clone or download this repository. Keep it in a stable folder.
2. Install Python 3.10 or later. Preview with `py -3 notify.py --preview` on Windows or `python3 notify.py --preview` on macOS. Add `--dry-run` to check silently.
3. In your **user** Codex `config.toml` (normally `~/.codex/config.toml`), add just one top-level `notify` line. Replace the example absolute path with yours:

```toml
# Windows (forward slashes are intentional)
notify = ["py", "-3", "C:/Tools/codex-notification-sounds/notify.py"]
```

```toml
# macOS
notify = ["python3", "/Users/YOUR_NAME/Tools/codex-notification-sounds/notify.py"]
```

Restart the Codex CLI. If you already have a `notify` setting, back it up and do not add a duplicate or overwrite an integration you need. Remove this line or restore your original to uninstall. The helper never edits your configuration. See the [official Codex config reference](https://developers.openai.com/codex/config-reference).

## Change the sound

Drop one or more local PCM WAV files into `sounds/`. Multiple files are chosen at random. When the folder has no supported audio, the helper uses the Windows system beep or the macOS built-in Glass sound. No restart is needed just to change clips. The repository ignores personal audio in this folder by default.

The author's private setup uses separately sourced voice clips for local experimentation. Those clips are not included, linked, or licensed by this project. Use your own recordings or sounds that you have permission to use.

This project targets the **Codex CLI on Windows and macOS**, not the hosted Codex Cloud or the Desktop app's native notification system. The helper does not record, store, or upload any part of the Codex notification payload.

## Tests

Run `python -m unittest -v`. Tests use generated silent audio and mock playback. The macOS playback command can be tested separately with the preview above.

Licensed under [MIT](LICENSE). No audio, brand, or third-party rights are granted.
