# freetype

## Changes

- **freetype**: no `-matomics -mbulk-memory` in the normal flavor.
  **pcre2**: `sed -i.bak` (macOS).
- **freetype** (build 3): `freetype-static` installs its licenses into
  `share/licenses/freetype-static`, so that packages linked with it can ship
  them; `freetype` ships the licenses of the static libraries it is linked
  with (`license_file`). Its run export keeps 2.x, as the pin in
  `variant.yaml`.
