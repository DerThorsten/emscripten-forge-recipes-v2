library(fastmatch)

stopifnot(is.function(coalesce))
stopifnot(is.function(ctapply))
stopifnot(is.function(fmatch))

# Example from fastmatch documentation
i = rnorm(2e6)
names(i) = as.integer(rnorm(2e6))
coalesce(names(i))

i = i[order(names(i))]
ctapply(i, names(i), sum)

x = as.integer(rnorm(1e6) * 1000000)
s = 1:100
stopifnot(identical(fmatch(s, x), match(s, x)))

# the same as match(), also on a second lookup (cached hash table)
tab <- c("a", "b", "c", "b")
stopifnot(identical(fmatch(c("b", "z", "c"), tab), c(2L, NA, 3L)))
stopifnot(identical(fmatch(c("c", "a"), tab), c(3L, 1L)))
stopifnot(identical(ctapply(c(1, 2, 3, 4), c(1, 1, 2, 2), sum), c(`1` = 3, `2` = 7)))
