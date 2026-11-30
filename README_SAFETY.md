# OTA safety rules (Settings v291+)

- `update.json` has a `releases` list. Every entry needs `version`, `file`, `sha256`. An entry without a valid 64-hex sha256 is never offered.
- The phone offers the **next step only**: on 2.0 with 2.1 and 2.2 published it shows 2.1; after installing it shows 2.2.
- Every zip (downloaded or picked in "Local update") is hashed on the phone and must match a sha256 in the cached list, and must be the next step. Not synced / unknown sha / skipped version / older version -> blocked with a toast.
- `make_update_json.py` (run by `.github/workflows/update-json.yml` on every release) builds the list; sha256 comes from the release asset. Release tags must be `v2.1`, `v2.2`, ...
