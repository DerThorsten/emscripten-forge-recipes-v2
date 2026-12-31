# sentencepiece

## Changes

- **sentencepiece**: `protoc` in build was 7.36, our `libprotobuf-static`
  is 7.37 (generated code did not compile); now `libprotobuf 7.37.*`.
- **sentencepiece**: installs its license into
  `share/licenses/sentencepiece-static`, so that packages linked with it can
  ship it.
