# R as a program under node: `Rscript test-node.R one two`.
# What `R CMD INSTALL` needs: arguments, the files of the machine, programs
# of the machine with R's environment and working directory, their output
# and exit status.
stopifnot(identical(commandArgs(TRUE), c("one", "two")))
stopifnot(!interactive())

# the real working directory and a real file, seen by R and by a program
stopifnot(file.exists("test-node.R"))
f <- tempfile()
writeLines("from R", f)
stopifnot(identical(system(paste("cat", shQuote(f)), intern = TRUE), "from R"))
system(paste("echo from sh >", shQuote(f)))
stopifnot(identical(readLines(f), "from sh"))
# (R counts on "." and ".." in a listing)
stopifnot(all(c(".", "..") %in% dir(tempdir(), all.files = TRUE)))

# exit status
stopifnot(system("true") == 0L, system("exit 3") == 3L)
x <- suppressWarnings(system2("sh", c("-c", shQuote("echo out; exit 4")), stdout = TRUE))
stopifnot(identical(as.character(x), "out"), attr(x, "status") == 4L)

# R's environment and working directory reach the program
Sys.setenv(R_TEST_NODE = "set in R")
stopifnot(identical(system("echo $R_TEST_NODE", intern = TRUE), "set in R"))
old <- setwd(tempdir())
stopifnot(identical(system("pwd -P", intern = TRUE), normalizePath(tempdir())))
setwd(old)

# pipes, both ways
p <- pipe("echo piped | tr a-z A-Z")
stopifnot(identical(readLines(p), "PIPED"))
close(p)
p <- pipe(paste("cat >", shQuote(f)), "w")
writeLines("through a pipe", p)
close(p)
stopifnot(identical(readLines(f), "through a pipe"))

stopifnot(nzchar(Sys.which("sh")), !nzchar(Sys.which("no-such-program-xyz")))

# R starts R (what INSTALL does for lazy loading)
out <- system2(file.path(R.home("bin"), "R"), c("--no-echo", "-e", shQuote("cat(1+1)")), stdout = TRUE)
stopifnot(identical(out, "2"))
cat("R under node: ok\n")
