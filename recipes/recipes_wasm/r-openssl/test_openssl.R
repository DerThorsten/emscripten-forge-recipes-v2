print('Loading openssl package')
library(openssl)
print('... openssl package loaded successfully')

test_1 <- function() {
    print(openssl_config())
}

test_2 <- function() {
    test_string <- "Hello, OpenSSL!"
    hash <- sha256(test_string)
    print(hash)
    stopifnot(nchar(hash) == 64)
}

test_3 <- function() {
    key <- rsa_keygen()
    print(key)
    stopifnot(inherits(key, "key"))
}

# the post-quantum functions of 3.0.0 need OpenSSL 3.5 or newer
test_4 <- function() {
    config <- openssl_config()
    stopifnot(config$mlkem, config$mldsa)
    key <- mlkem_keygen()
    out <- kem_encapsulate(key$pubkey)
    stopifnot(identical(kem_decapsulate(out$ciphertext, key), out$secret))
    key <- mldsa_keygen()
    message <- charToRaw("Hello, OpenSSL!")
    stopifnot(signature_verify(message, signature_create(message, NULL, key), NULL, key$pubkey))
}

print("Running test_1")
test_1()

print("Running test_2")
test_2()

print("Running test_3")
test_3()

print("Running test_4")
test_4()
