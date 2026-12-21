library(sys)

stopifnot(is.function(exec_wait))
stopifnot(is.function(exec_internal))
stopifnot(is.function(exec_status))

# as_text() is compiled code (no processes needed)
x <- as_text(charToRaw("hello\nworld\n"))
print(x)
stopifnot(identical(x, c("hello", "world")))
