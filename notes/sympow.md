# sympow

## Changes

- **sympow**: the threads flavor is built with `-Wno-js-compiler`. Its
  `Configure` tries every flag with `-Werror`, and each threaded link warns
  (see "Known, not fixed yet"), so it found no usable flag ("moving to 21st
  century and adding GNU feature are denied").
