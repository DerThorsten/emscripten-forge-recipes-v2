# iminuit

## Changes

- **iminuit** 2.34.0 (version update, 2026-12-26): the patch
  `fix-hessian-shape.patch` is gone. 2.34.0 compares the two sides of the
  Hessian as `py::ssize_t` (`flatten_hessian` in `src/fcn.cpp`), which is
  what the patch was for (a signed with an unsigned size).
  `overwriteProp.cmake` sets the cmake policy CMP0190 to OLD: 2.34.0 asks
  for the policies up to cmake 4.4, and with CMP0190 (cmake 4.1) FindPython
  runs the interpreter it is given through `CMAKE_CROSSCOMPILING_EMULATOR`,
  which is node here ("Could NOT find Python (missing: Interpreter)"). Other
  cmake packages that find Python will need the same once they ask for
  policies of cmake >= 4.1.
