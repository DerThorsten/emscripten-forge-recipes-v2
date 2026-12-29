# palp

## Changes

- **palp**: linked with `-sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=16mb`, and
  with `-sINITIAL_MEMORY=256mb` in the threads flavor. No program of the old
  package ran: "Aborted(OOM)", then "memory access out of bounds" (large
  arrays on a 64 kB stack); with threads it did not link ("initial memory
  too small, 48249424 bytes needed"). New test: `poly.x` counts the lattice
  points of a triangle and of its dual, in node (before: file checks only).
