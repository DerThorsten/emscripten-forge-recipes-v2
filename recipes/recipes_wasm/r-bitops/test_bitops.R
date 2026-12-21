library(bitops)

stopifnot(bitAnd(12L, 10L) == 8)
stopifnot(bitOr(12L, 10L) == 14)
stopifnot(bitXor(12L, 10L) == 6)
stopifnot(bitShiftL(1L, 4L) == 16)
stopifnot(cksum("abc") == 1219131554)
print(bitAnd(5L, 3L))
