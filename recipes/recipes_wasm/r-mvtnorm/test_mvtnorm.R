library(mvtnorm)

test_1 <- function() {
    p <- 3
    x <- rep(0, p)
    dens <- dmvnorm(x, mean = rep(0, p), sigma = diag(p), log = FALSE, checkSymmetry = TRUE)
    print(dens)
    stopifnot(is.numeric(dens), length(dens) == 1)
}

test_2 <- function() {
    p <- 3
    n <- 5
    samples <- rmvnorm(
        n,
        mean = rep(0, p),
        sigma = diag(p),
        method = "chol",
        checkSymmetry = TRUE
    )
    print(samples)
    stopifnot(is.matrix(samples), nrow(samples) == n, ncol(samples) == p)
}

print("Running test_1")
test_1()

print("Running test_2")
test_2()

# pmvnorm runs the Fortran code (mvt.f, with a COMMON block)
test_3 <- function() {
    p <- pmvnorm(lower = rep(-Inf, 3), upper = rep(0, 3), mean = rep(0, 3), sigma = diag(3))
    print(p)
    stopifnot(abs(p - 0.125) < 1e-3)
    q <- pmvt(lower = rep(-Inf, 2), upper = rep(0, 2), df = 3, corr = diag(2))
    print(q)
    stopifnot(abs(q - 0.25) < 1e-3)
}

print("Running test_3")
test_3()
