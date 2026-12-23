C     A COMMON block that no BLOCK DATA initialises: flang gave it common
C     linkage, which LLVM cannot write into a wasm object.
      SUBROUTINE SETCOM(N)
      INTEGER N, K
      COMMON /SHARED/ K
      K = N
      END
