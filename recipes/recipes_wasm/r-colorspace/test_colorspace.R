library(colorspace)

q4 <- qualitative_hcl(4, palette = "Dark 3")
stopifnot(length(q4) == 4L, all(grepl("^#[0-9A-F]{6}$", q4)))

# compiled conversion: sRGB red to hex and back
red <- sRGB(1, 0, 0)
stopifnot(identical(hex(red), "#FF0000"))
lab <- as(red, "LAB")
stopifnot(abs(coords(lab)[1, "L"] - 53.24) < 0.1)
back <- as(lab, "sRGB")
stopifnot(all(abs(coords(back) - c(1, 0, 0)) < 1e-4))
