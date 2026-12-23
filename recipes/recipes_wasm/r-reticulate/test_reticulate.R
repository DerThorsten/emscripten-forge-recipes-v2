# reticulate through its documented public API only, as a user would:
# nothing configured, no environment variable, no reticulate::: function,
# Python not initialised before. Each line "PASS/FAIL <id> <what>" is one check.
# Python is lib/libpythonX.Y.so of the environment (the package `libpython`),
# which reticulate loads with dlopen; R is the normal R, without Python.
.n <- c(PASS = 0L, FAIL = 0L)
check <- function(id, what, expr) {
  r <- tryCatch(
    withCallingHandlers(isTRUE(expr), warning = function(w) {
      cat("  (warning in", id, ":", conditionMessage(w), ")\n")
      invokeRestart("muffleWarning")
    }),
    error = function(e) structure(FALSE, msg = conditionMessage(e)))
  status <- if (isTRUE(r)) "PASS" else "FAIL"
  .n[[status]] <<- .n[[status]] + 1L
  cat(status, id, what, if (!is.null(attr(r, "msg"))) paste("\n     error:", attr(r, "msg")), "\n")
  invisible(r)
}

## a. load ------------------------------------------------------------------
check("a1", "library(reticulate)", { library(reticulate); "package:reticulate" %in% search() })
check("a2", "Python is not initialised by loading", !py_available())

## b. start-up --------------------------------------------------------------
check("b1", "py_available(initialize = TRUE)", py_available(initialize = TRUE))
cfg <- NULL
check("b2", "py_config()", { cfg <<- py_config(); print(cfg); inherits(cfg, "py_config") && isTRUE(cfg$available) })
check("b3", "py_run_string(\"print('hello')\") prints", {
  out <- py_capture_output(py_run_string("print('hello from python')"))
  cat("     captured:", out); grepl("hello from python", out) })
check("b4", "py_eval('1+1') == 2", py_eval("1+1") == 2)
check("b5", "sys.version / sys.platform", {
  sys <- import("sys"); cat("     sys.version:", sys$version, "\n     sys.platform:", sys$platform, "\n")
  sys$platform == "emscripten" })
check("b6", "py_version(), py_exe(), py_numpy_available()", {
  cat("     py_version:", as.character(py_version()), " py_exe:", py_exe(), " numpy:", py_numpy_available(), "\n")
  py_version() >= "3.14" && py_numpy_available() })
check("b7", "print() of Python goes to R's stdout without capture", { py_run_string("print('direct print')"); TRUE })
check("b8", "builtins", { bi <- import_builtins(); bi$len(list(1, 2, 3)) == 3 && bi$sum(c(1, 2, 3)) == 6 })
check("b9", "import_main(), py_module_available()", {
  main <- import_main(); main$zz <- 5L
  py_eval("zz") == 5L && py_module_available("json") && !py_module_available("no_such_module_xyz") })

## c. conversions -----------------------------------------------------------
check("c1", "numeric / integer / logical / character vectors round trip", {
  identical(py_to_r(r_to_py(c(1.5, 2.5))), c(1.5, 2.5)) &&
    identical(py_to_r(r_to_py(1:3)), 1:3) &&
    identical(py_to_r(r_to_py(c(TRUE, FALSE))), c(TRUE, FALSE)) &&
    identical(py_to_r(r_to_py(c("a", "b"))), c("a", "b")) })
check("c2", "scalars, NULL <-> None", {
  identical(py_to_r(r_to_py(42L)), 42L) && identical(py_to_r(r_to_py("x")), "x") &&
    is.null(py_to_r(r_to_py(NULL))) && is.null(py_eval("None")) })
check("c3", "named list <-> dict", {
  d <- r_to_py(list(a = 1L, b = "two", c = c(1, 2)))
  inherits(d, "python.builtin.dict") && identical(py_to_r(d), list(a = 1L, b = "two", c = c(1, 2))) })
check("c4", "unnamed list <-> list, nested", {
  l <- r_to_py(list(1L, "a", list(2L, 3L)))
  # (a Python list of ints becomes an R integer vector)
  inherits(l, "python.builtin.list") && identical(py_to_r(l), list(1L, "a", 2:3)) &&
    identical(py_eval("[1, 'a', [2.5, None]]"), list(1L, "a", list(2.5, NULL))) })
check("c5", "dict(), tuple(), py_dict()", {
  d <- dict(x = 1L, y = "b"); t <- tuple(1L, "a", 3.5)
  inherits(d, "python.builtin.dict") && inherits(t, "python.builtin.tuple") &&
    identical(py_to_r(t), list(1L, "a", 3.5)) && py_len(d) == 2L && py_len(t) == 3L &&
    identical(py_to_r(py_dict(list("k1", "k2"), list(1L, 2L))), list(k1 = 1L, k2 = 2L)) })
check("c6", "strings: unicode both ways", {
  s <- "gr\u00fc\u00dfe \u4e16\u754c \U0001F600"
  py_run_string("u = 'gr\\u00fc\\u00dfe \\u4e16\\u754c \\U0001F600'")
  identical(py_to_r(r_to_py(s)), s) && identical(py$u, s) && py_eval("len(u)") == 10L && nchar(py$u) == 10L })
check("c7", "py$x <- value, then visible in Python; r.x visible from Python", {
  py$from_r <- c(10, 20, 30)
  assign("r_side", list(a = 1L, b = "bee"), envir = globalenv())
  py_run_string("total = sum(from_r); got = r.r_side['b']; r.made_in_python = [1, 2, 3]")
  py$total == 60 && py$got == "bee" && identical(get("made_in_python", globalenv()), 1:3) })
check("c8", "R calls a Python function (def, lambda, keyword arguments)", {
  py_run_string("def add(a, b=10, *, scale=1):\n    return (a + b) * scale")
  f <- py_eval("lambda x: x * 2")
  py$add(1, 2) == 3 && py$add(1) == 11 && py$add(1, scale = 3) == 33 && f(21) == 42 &&
    py_to_r(py_call(py$add, 5, b = 5)) == 10 })
check("c9", "Python calls back an R function (py_func, plain closure, keyword args, R error -> Python exception)", {
  py$r_fun <- function(x, y = 1) x * 100 + y
  py$r_func2 <- py_func(function(a, b = 2) a^b)
  py_run_string("cb1 = r_fun(3)\ncb2 = r_fun(3, y=7)\ncb3 = r_func2(3)\ncb4 = [r_fun(i) for i in range(3)]")
  py$r_bad <- function() stop("boom from R")
  py_run_string("try:\n    r_bad()\n    caught = 'no'\nexcept Exception as e:\n    caught = str(e)")
  cat("     R error seen in Python as:", py$caught, "\n")
  py$cb1 == 301 && py$cb2 == 307 && py$cb3 == 9 && identical(py$cb4, c(1, 101, 201)) && grepl("boom from R", py$caught) })
check("c10", "convert = FALSE objects, py_has_attr, py_get_attr, py_set_attr, py_list_attributes, py_str, py_repr", {
  os <- import("os", convert = FALSE)
  p <- os$path$join("a", "b")
  inherits(p, "python.builtin.str") && py_to_r(p) == "a/b" && py_has_attr(os, "getcwd") &&
    !py_has_attr(os, "nope_nope") && "getcwd" %in% py_list_attributes(os) &&
    py_str(r_to_py(list(1L, 2L))) == "[1, 2]" && py_repr(r_to_py("a")) == "'a'" &&
    { types <- import("types"); ns <- types$SimpleNamespace(); py_set_attr(ns, "q", 9L); py_to_r(py_get_attr(ns, "q")) == 9L } })
check("c11", "iterators and generators: iterate(), iter_next(), as_iterator(), py_iterator()", {
  py_run_string("def gen(n):\n    for i in range(n):\n        yield i * i")
  g <- py$gen(4L)
  first <- iter_next(g); rest <- iterate(g)
  it <- as_iterator(c(5, 6, 7))
  seq_gen <- function(x) { n <- 0; function() { n <<- n + 1; if (n > x) NULL else n } }
  py$r_iter <- py_iterator(seq_gen(4))
  first == 0 && identical(rest, c(1L, 4L, 9L)) && iter_next(it) == 5 &&
    py_eval("sum(r_iter)") == 10 && identical(iterate(py_eval("iter('abc')")), c("a", "b", "c")) })
check("c12", "with() context manager and %as%", {
  py_run_string("import io\nclass CM:\n    log = []\n    def __enter__(self):\n        CM.log.append('enter'); return 'resource'\n    def __exit__(self, *a):\n        CM.log.append('exit'); return False")
  got <- NULL
  with(py$CM() %as% res, { got <- res })
  identical(got, "resource") && identical(py_eval("CM.log"), c("enter", "exit")) })
check("c13", "Python classes: PyClass, methods, attributes, inheritance from R", {
  Hi <- PyClass("Hi", list(name = NULL, `__init__` = function(self, name) { self$name <- name; NULL },
                           say_hi = function(self) paste0("Hi ", self$name)))
  a <- Hi("World"); a$say_hi() == "Hi World" && a$name == "World" })
check("c14", "py_run_file(), source_python(), py_save_object/py_load_object", {
  f <- tempfile(fileext = ".py"); writeLines(c("file_var = 123", "def file_fun(x):", "    return x + 1"), f)
  r1 <- py_run_file(f); source_python(f, envir = environment())
  p <- tempfile(); py_save_object(r_to_py(list(1L, "a")), p)
  r1$file_var == 123L && file_fun(1L) == 2L && identical(py_load_object(p), list(1L, "a")) })
check("c15", "dates, raw/bytes, complex, big ints, factors, NA", {
  d <- py_to_r(r_to_py(as.Date("2026-12-22")))
  b <- r_to_py(as.raw(c(1, 2, 255)))
  identical(d, as.Date("2026-12-22")) && inherits(b, "python.builtin.bytearray") &&
    identical(py_to_r(b), as.raw(c(1, 2, 255))) && identical(py_eval("1+2j"), 1 + 2i) &&
    identical(py_eval("2**31 - 1"), .Machine$integer.max) && py_eval("2**31") == 2^31 &&
    py_eval("2**40") == 2^40 && identical(py_eval("[1, 2**40]"), list(1L, 2^40)) && py_eval("-2**35") == -2^35 && py_str(py_eval("2**100", convert = FALSE)) == "1267650600228229401496703205376" &&
    identical(py_to_r(r_to_py(factor(c("a", "b")))), c("a", "b")) && is.na(py_to_r(r_to_py(NA_real_))) })
check("c16", "operators and comparisons on Python objects, py_len, py_bool, [ ] indexing", {
  a <- r_to_py(3L); l <- r_to_py(list(1L, 2L, 3L)); dd <- py_eval("{'k': [1, 2]}", convert = FALSE)
  py_to_r(a + 2L) == 5L && py_to_r(a * a) == 9L && py_to_r(a > 2L) && py_len(l) == 3L && py_bool(l) &&
    py_to_r(l[0L]) == 1L && py_to_r(dd["k"][1L]) == 2L && py_id(a) == py_id(a) && !py_is_null_xptr(a) })

## d. numpy -----------------------------------------------------------------
np <- NULL
check("d1", "import('numpy')", { np <<- import("numpy"); cat("     numpy", np$`__version__`, "\n"); TRUE })
check("d2", "R matrix -> numpy -> R (integer, double, complex, logical; column major kept)", {
  m <- matrix(1:6, nrow = 2); md <- matrix(c(1.5, 2, 3, 4), 2)
  a <- np$array(m, dtype = "int32") ; pm <- r_to_py(m)
  identical(py_to_r(pm), m) && identical(py_to_r(a), m) && identical(py_eval("__import__('numpy').array([1, 2], dtype='int32')"), array(1:2)) &&
    is.double(py_eval("__import__('numpy').array([2**40], dtype='int64')")) && identical(dim(py_to_r(r_to_py(md))), c(2L, 2L)) && identical(py_to_r(r_to_py(md)), md) &&
    identical(py_to_r(pm$shape), list(2L, 3L)) && py_to_r(pm$dtype$name) == "int32" && py_to_r(pm$flags$f_contiguous) &&
    identical(py_to_r(r_to_py(matrix(c(TRUE, FALSE, TRUE, TRUE), 2))), matrix(c(TRUE, FALSE, TRUE, TRUE), 2)) &&
    identical(py_to_r(r_to_py(matrix(c(1+1i, 2, 3, 4i), 2))), matrix(c(1+1i, 2, 3, 4i), 2)) })
check("d3", "numpy computation: dot, linalg.solve, sum over axis, 3d array, array_reshape", {
  A <- matrix(c(4, 2, 7, 6), 2); b <- c(1, 2)
  x <- np$linalg$solve(A, b)
  arr <- py_to_r(import("numpy", convert = FALSE)$arange(24L)$reshape(c(2L, 3L, 4L)))
  all.equal(as.vector(A %*% x), b) && all.equal(np$dot(A, A), A %*% A) &&
    identical(dim(arr), c(2L, 3L, 4L)) && all.equal(as.vector(np$sum(A, axis = 0L)), colSums(A)) &&
    identical(dim(array_reshape(1:6, c(2, 3))), c(2L, 3L)) && array_reshape(1:6, c(2, 3))[1, 2] == 2L })
check("d4", "numpy array made in Python arrives in R; R vector seen as ndarray in Python", {
  py_run_string("import numpy as np\nmy_arr = np.ones((2, 2)) * 5\ndef kind(x):\n    return type(x).__name__ + ':' + str(x.dtype)")
  py$my_arr[1, 1] == 5 && identical(dim(py$my_arr), c(2L, 2L)) && py$kind(np_array(c(1, 2, 3))) == "ndarray:float64" &&
    py$kind(np_array(1:3, dtype = "float32")) == "ndarray:float32" })

## e. errors ----------------------------------------------------------------
check("e1", "Python exception -> R error with the Python message", {
  e <- tryCatch(py_run_string("raise ValueError('bad value 42')"), error = function(e) e)
  cat("     R condition message:", gsub("\n", " | ", conditionMessage(e)), "\n     class:", paste(class(e), collapse = ", "), "\n")
  inherits(e, "error") && grepl("ValueError: bad value 42", conditionMessage(e)) && inherits(e, "python.builtin.ValueError") })
check("e2", "py_last_error() has type, value, traceback", {
  le <- py_last_error(); cat("     py_last_error()$type:", le$type, " value:", le$value, "\n")
  le$type == "ValueError" && grepl("bad value 42", le$value) && length(le$traceback) > 0 })
check("e3", "exceptions from called function, ZeroDivisionError, ImportError, KeyError; tryCatch on Python class", {
  e1 <- tryCatch(py_eval("1/0"), python.builtin.ZeroDivisionError = function(e) "zde")
  e2 <- tryCatch(import("no_such_module_xyz"), error = function(e) conditionMessage(e))
  e3 <- tryCatch(py_eval("{}['k']"), python.builtin.KeyError = function(e) "ke")
  identical(e1, "zde") && grepl("No module named", e2) && identical(e3, "ke") })
check("e4", "R keeps working after the errors (R and Python)", {
  py_clear_last_error()
  is.null(py_last_error()) && py_eval("21 * 2") == 42 && sum(1:10) == 55 })
check("e5", "exception through R callback through Python back to R", {
  py$r_bad2 <- function() stop("deep R error")
  py_run_string("def call_it(f):\n    return f()")
  e <- tryCatch(py$call_it(py$r_bad2), error = function(e) conditionMessage(e))
  grepl("deep R error", e) && py_eval("3") == 3L })
check("e6", "py_capture_output (stdout and stderr), py_suppress_warnings", {
  o <- py_capture_output({ py_run_string("import sys\nprint('to stdout')\nprint('to stderr', file=sys.stderr)") })
  o1 <- py_capture_output(py_run_string("print('only out')"), type = "stdout")
  grepl("to stdout", o) && grepl("to stderr", o) && o1 == "only out\n" })

## f. stdlib side modules ---------------------------------------------------
check("f1", "import('sqlite3'): create, insert, query", {
  sqlite3 <- import("sqlite3"); con <- sqlite3$connect(":memory:")
  con$execute("create table t (a integer, b text)")
  con$executemany("insert into t values (?, ?)", list(tuple(1L, "x"), tuple(2L, "y")))
  rows <- con$execute("select sum(a), group_concat(b) from t")$fetchall()
  cat("     sqlite", sqlite3$sqlite_version, " rows:", py_str(r_to_py(rows)), "\n")
  rows[[1]][[1]] == 3L && rows[[1]][[2]] == "x,y" })
check("f2", "more stdlib: json, re, datetime, decimal, hashlib, zlib, ctypes, struct, math, collections", {
  json <- import("json"); hashlib <- import("hashlib"); zlib <- import("zlib"); ctypes <- import("ctypes")
  identical(json$loads(json$dumps(list(a = 1L, b = list(1L, 2L)))), list(a = 1L, b = 1:2)) &&
    hashlib$sha256(charToRaw("abc"))$hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" &&
    zlib$decompress(zlib$compress(charToRaw("hello hello hello")))$decode() == "hello hello hello" &&
    ctypes$sizeof(ctypes$c_void_p) == .Machine$sizeof.pointer &&
    py_eval("__import__('decimal').Decimal('1.1') + __import__('decimal').Decimal('2.2') == __import__('decimal').Decimal('3.3')") &&
    py_eval("__import__('collections').Counter('aab')['a']") == 2L })

## g. stack -----------------------------------------------------------------
check("g1", "import json, deep json nesting (200)", {
  py_run_string("import json\ndeep = json.loads('[' * 200 + ']' * 200)\nd = 0\nwhile deep:\n    deep = deep[0]; d += 1")
  py$d == 199L })
check("g2", "Python recursion depth 500", {
  py_run_string("def rec(n):\n    return 0 if n == 0 else 1 + rec(n - 1)")
  py$rec(500L) == 500L })
check("g3", "sys.getrecursionlimit and a RecursionError that is caught (no crash of the module)", {
  py_run_string("import sys\nlimit = sys.getrecursionlimit()\ndef inf(n):\n    return inf(n + 1)\ntry:\n    inf(0)\n    rec_result = 'no error'\nexcept RecursionError as e:\n    rec_result = 'RecursionError'")
  cat("     recursion limit:", py$limit, " result:", py$rec_result, "\n")
  py$rec_result == "RecursionError" && py_eval("1+1") == 2L })
check("g5", "numpy works after the deep recursions", {
  sum(import("numpy")$arange(10L)) == 45 })

# (not deeper: about 50 levels overflow the stack of the JavaScript engine)
check("g4", "R -> Python -> R -> ... nesting 10 deep", {
  py_run_string("def ping(f, n):\n    return n if n == 0 else f(n - 1)")
  pong <- function(n) py$ping(pong, n)
  py$ping(pong, 10L) == 0L })

## h. environments ------------------------------------------------------------
check("h1", "what would create or change a Python environment gives a clear error", {
  e1 <- tryCatch(py_install("requests"), error = function(e) conditionMessage(e))
  e2 <- tryCatch(conda_list(), error = function(e) conditionMessage(e))
  cat("     py_install():", e1, "\n")
  grepl("not available on Emscripten", e1) && grepl("not available on Emscripten", e2) })

cat("\nSUMMARY passed:", .n[["PASS"]], " failed:", .n[["FAIL"]], "\n")
stopifnot(.n[["FAIL"]] == 0L, .n[["PASS"]] > 40L)
