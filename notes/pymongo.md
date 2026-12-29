# pymongo

## Changes

- **pymongo, asyncpg**: `python-ssl` in run (both import `ssl` on import).
  **scikit-bio**: `python-sqlite3` in run (`skbio.metadata` imports
  `sqlite3`). **torchvision**: `python-lzma` in run
  (`torchvision.datasets.utils` imports `lzma`).
