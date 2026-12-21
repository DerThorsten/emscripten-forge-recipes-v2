library(SnowballC)

stopifnot("english" %in% getStemLanguages())

# Example from SnowballC documentation
x <- wordStem(c("win", "winning", "winner"))
print(x)
stopifnot(identical(x, c("win", "win", "winner")))
stopifnot(identical(wordStem("running", language = "english"), "run"))
