library(nnet)

set.seed(123)
nn.iris <- nnet(Species ~ ., data = iris, size = 3, trace = FALSE)
print(summary(nn.iris))
pred <- predict(nn.iris, iris, type = "class")
stopifnot(mean(pred == iris$Species) > 0.9)
