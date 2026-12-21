library(rappdirs)

path <- user_data_dir("MyApp", "MyCompany")
print(path)
stopifnot(is.character(path), length(path) == 1L)
stopifnot(grepl("MyApp", path, fixed = TRUE))
stopifnot(grepl("MyApp", user_cache_dir("MyApp"), fixed = TRUE))
stopifnot(grepl("1.2", user_config_dir("MyApp", version = "1.2"), fixed = TRUE))
