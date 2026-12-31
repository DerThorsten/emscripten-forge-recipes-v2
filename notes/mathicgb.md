# mathicgb

## Changes

- **mathicgb**: the package is named `mathicgb-static` (it ships
  `libmathicgb.a`; the plain name stays free for a shared build). It still
  has the `mgb` program too.
- **mathicgb**: installs its licenses into `share/licenses/mathicgb-static`,
  so that packages linked with it can ship them.
