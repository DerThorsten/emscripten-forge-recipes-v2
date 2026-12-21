library(xfun)

x = c("Hello world 123!", "a  &b*^##c 456")
ids = xfun::alnum_id(x)
stopifnot(identical(ids, c("hello-world-123", "a-b-c-456")))
# only keep alphabetical chars
stopifnot(identical(xfun::alnum_id(x, "[^[:alpha:]]+"), c("hello-world", "a-b-c")))
# when text contains HTML tags
stopifnot(identical(xfun::alnum_id("<h1>Hello <strong>world</strong>!"), "hello-world"))

stopifnot(identical(xfun::numbers_to_words(5), "five"))
stopifnot(identical(xfun::with_ext("a/b.txt", "md"), "a/b.md"))
stopifnot(identical(xfun::sans_ext("a/b.tar.gz"), "a/b"))
