library(zoo)

stopifnot(identical(MATCH(1:5, 2:3), c(NA, 1L, 2L, NA, NA)))

x.date <- as.Date(paste(2004, rep(1:4, 4:1), seq(1, 20, 2), sep = "-"))
x <- zoo(1:10, x.date)
# averaging over values in a month
x2 <- aggregate(x, as.yearmon, mean)
stopifnot(length(x2) == 4L)
stopifnot(identical(as.numeric(x2)[1], 2.5))

# rolling mean (compiled code)
r <- rollmean(zoo(1:10), 3)
stopifnot(identical(as.numeric(r), as.numeric(2:9)))

# NA handling
z <- zoo(c(1, NA, 3))
stopifnot(identical(as.numeric(na.approx(z)), c(1, 2, 3)))
