# Thunder Next OTA

Update feed for **Thunder OS** (LG V60 ThinQ 5G, `timelm`).

The Thunder OS page in Settings reads [`update.json`](update.json) from this repo and compares
its `version` with the version installed on the phone (`ro.thunder.version`).

| State | What the banner shows |
|---|---|
| Same or older version in `update.json` | `Version up to date` (tap = check again) |
| Newer version in `update.json` | red pill `New version X available` (tap = open `url`) |

## update.json

```json
{
  "version": "2.1",
  "url": "https://github.com/aqbaloch6205/Thunder_Next_Ota/releases/latest",
  "changelog": "What's new"
}
```

| Field | Meaning |
|---|---|
| `version` | Latest Thunder OS version, dotted numbers (`2.0`, `2.0.1`, `2.1`). A leading `v` is ignored. |
| `url` | Opened when the user taps the "New version" pill (release page or direct zip link). |
| `changelog` | Free text for humans. Not shown in the app yet. |

The phone reads this file from:
`https://raw.githubusercontent.com/aqbaloch6205/Thunder_Next_Ota/main/update.json`

## Publishing a new version

1. Build the ROM and note its version (this is the value of `ro.thunder.version` in that build).
2. Create a GitHub **Release** (tag `v2.1`) and attach the ROM zip.
3. Edit `update.json`: raise `version`, update `changelog`, keep `url` pointing to the release.
4. Commit and push to `main`.

Phones see it on the next check (opening the Thunder OS page, at most once every 10 minutes;
tapping the pill forces a check). GitHub caches raw files for about 5 minutes, so allow that much delay.

## Notes

- The repo must stay **public**, otherwise the raw link returns 404 and phones never see updates.
- The installed version comes from `ro.thunder.version` (default `2.0`). Bump it in every new build,
  otherwise the phone keeps showing "New version" after updating.
- A different feed can be used per device with `setprop persist.thunder.update_url <raw json url>`.
- Instead of `update.json`, the GitHub releases API also works
  (`https://api.github.com/repos/aqbaloch6205/Thunder_Next_Ota/releases/latest`):
  the tag is used as the version and the release page as the link.
