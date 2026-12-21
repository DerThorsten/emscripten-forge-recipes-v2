library(truncnorm)

close <- function(x, y) abs(x - y) < 1e-6

# Without truncation it is the normal distribution
stopifnot(close(dtruncnorm(0, a = -Inf, b = Inf), dnorm(0)))
stopifnot(close(ptruncnorm(0, a = -Inf, b = Inf), 0.5))
stopifnot(close(qtruncnorm(0.95, a = -Inf, b = Inf), qnorm(0.95)))
stopifnot(close(etruncnorm(a = -Inf, b = Inf), 0))
stopifnot(close(vtruncnorm(a = -Inf, b = Inf), 1))

# Truncated to [0, Inf): the half-normal distribution
stopifnot(close(etruncnorm(a = 0, b = Inf), sqrt(2 / pi)))
x <- rtruncnorm(n = 100, a = 1, b = 2)
stopifnot(length(x) == 100, all(x >= 1), all(x <= 2))
print(summary(x))
