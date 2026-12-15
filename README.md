# AraSoft Metadata · ASMeta

[العربية](README.ar.md) · [Browse the source catalogue](data/catalogue.csv)

AraSoft Metadata documents Arabic software across computers and operating systems. The first collection covers 91 MSX records. Contributions for PC, Macintosh and other platforms are welcome. The planned site is `asmeta.aratab.com`.

Use the CSV directly or build a searchable bilingual site and static JSON files. All source data needed to build this edition is included. No accounts, API keys, ROMs or external services are needed.

## Build and test

Run from the repository root with Python 3.9 or newer. The scripts use the standard library.

```sh
python3 -m unittest
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

Open [the local catalogue](http://127.0.0.1:8000/). Move an existing `public/` directory aside before rebuilding. Serve only the new contents of `public/` on a static web host.

| Relative path | Contents |
| --- | --- |
| `catalogue.csv` | UTF-8 source table |
| `api/v1/database.json` | All records as an array |
| `api/v1/software/AS000001.json` | All records for one title |
| `api/v1/sha1/a7c116e987f561aaa6199c3018433c431268ca86.json` | One exact file match |

## How to read and contribute

Each row describes one file. Keep the software ID (`AS`), release ID (`AR`) and dump ID (`AD`) stable. Another dump of the same release keeps its first two IDs. Use lowercase SHA-1 of the uncompressed file. Separate platforms and language codes with `|`. Leave unknown values blank.

The initial records combine file fingerprints and embedded identifiers with [Sakhr Archives](https://sakhrarchives.com/) catalogue facts and editorial title corrections. Each row gives its source and matching method. The embedded code and archive code may differ. The AX-370 entry records a firmware comparison. English names may be editorial translations.

Submit corrections through issues or pull requests with a source and the relevant ID. Edit `data/catalogue.csv` directly. The optional `import_msx.py` imports legacy research exports from a directory containing `filename-preview.csv` and `romm-local.csv`. Redirect its output to a separate file and review differences before merging. This importer covers only the MSX subset.

Please exclude software binaries, private paths and third-party artwork or descriptions without redistribution permission.
