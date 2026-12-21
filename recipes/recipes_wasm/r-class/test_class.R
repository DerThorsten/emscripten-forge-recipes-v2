library(class)

# knn() requires matrix or data frame inputs for the features
train_data <- matrix(c(1, 1,   2, 2,   10, 10,   11, 11), ncol = 2, byrow = TRUE)
test_data  <- matrix(c(1.5, 1.5,   10.5, 10.5), ncol = 2, byrow = TRUE)
train_labels <- as.factor(c("Low", "Low", "High", "High"))

# k = 1 runs the compiled C code
predictions <- knn(train = train_data, test = test_data, cl = train_labels, k = 1)
print(predictions)
stopifnot(identical(as.character(predictions), c("Low", "High")))

# self-organising map and LVQ also use compiled code
set.seed(1)
cd <- lvqinit(train_data, train_labels, k = 1)
stopifnot(is.list(cd))
