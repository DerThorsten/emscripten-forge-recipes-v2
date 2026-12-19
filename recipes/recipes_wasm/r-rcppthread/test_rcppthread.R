library(RcppThread)

cores <- detectCores()
print(cores)
stopifnot(is.numeric(cores), cores >= 1)
