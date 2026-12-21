library(bit)

x <- as.bit(TRUE)
y <- as.bit(FALSE)

print(x & y)
print(x | y)
print(x != y)
print(x == y)
print(x && y)
print(x || y)

b <- as.bit(c(TRUE, FALSE, TRUE, TRUE, FALSE))
stopifnot(length(b) == 5, sum(b) == 3)
stopifnot(identical(as.logical(!b), c(FALSE, TRUE, FALSE, FALSE, TRUE)))
stopifnot(identical(as.integer(as.which(b)), c(1L, 3L, 4L)))

# fast integer sorting and set operations
stopifnot(identical(bit_sort_unique(c(3L, 1L, 2L, 3L, 1L)), 1:3))
stopifnot(identical(bit_intersect(c(1L, 2L, 5L), c(2L, 5L, 7L)), c(2L, 5L)))
