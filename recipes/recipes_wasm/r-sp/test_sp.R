library(sp)

crs <- CRS("+proj=longlat +datum=WGS84")
stopifnot(inherits(crs, "CRS"))

data(state)
dms <- dd2dms(state.center$y, NS = TRUE)
stopifnot(inherits(dms, "DMS"))
stopifnot(all(abs(as.numeric(dd2dms(state.center$y)) - state.center$y) < 1e-6))

x = GridTopology(c(0,0), c(1,1), c(5,5))
stopifnot(class(x) == "GridTopology")
y = SpatialGrid(grid = x)
stopifnot(class(y) == "SpatialGrid")
stopifnot(nrow(coordinates(x)) == 25L)

# point in polygon uses compiled code
square <- matrix(c(0,0, 4,0, 4,4, 0,4, 0,0), ncol = 2, byrow = TRUE)
inside <- point.in.polygon(c(1, 5), c(1, 5), square[, 1], square[, 2])
stopifnot(identical(as.integer(inside), c(1L, 0L)))
