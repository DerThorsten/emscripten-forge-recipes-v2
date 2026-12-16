#include <zstd.h>
#include <iostream>
#include <cstring>
#include <vector>

int main() {
    // Test 1: Check zstd version
    unsigned version = ZSTD_versionNumber();
    std::cout << "Zstd version: " << ZSTD_versionString() << " (" << version << ")" << std::endl;
    
    // Test 2: Simple compression/decompression test
    const char* original = "Hello, Zstandard! This is a test of the compression library.";
    size_t originalSize = std::strlen(original) + 1;
    
    std::cout << "Original data: \"" << original << "\" (" << originalSize << " bytes)" << std::endl;
    
    // Compress
    size_t compressBound = ZSTD_compressBound(originalSize);
    std::vector<char> compressed(compressBound);
    
    size_t compressedSize = ZSTD_compress(
        compressed.data(), compressed.size(),
        original, originalSize,
        1  // compression level
    );
    
    if (ZSTD_isError(compressedSize)) {
        std::cerr << "Compression error: " << ZSTD_getErrorName(compressedSize) << std::endl;
        return 1;
    }
    
    std::cout << "Compressed size: " << compressedSize << " bytes" << std::endl;
    
    // Decompress
    unsigned long long decompressedSize = ZSTD_getFrameContentSize(compressed.data(), compressedSize);
    
    if (decompressedSize == ZSTD_CONTENTSIZE_ERROR) {
        std::cerr << "Not a valid zstd compressed frame" << std::endl;
        return 1;
    }
    
    if (decompressedSize == ZSTD_CONTENTSIZE_UNKNOWN) {
        std::cerr << "Original size unknown" << std::endl;
        return 1;
    }
    
    std::vector<char> decompressed(decompressedSize);
    
    size_t const dSize = ZSTD_decompress(
        decompressed.data(), decompressed.size(),
        compressed.data(), compressedSize
    );
    
    if (ZSTD_isError(dSize)) {
        std::cerr << "Decompression error: " << ZSTD_getErrorName(dSize) << std::endl;
        return 1;
    }
    
    std::cout << "Decompressed size: " << dSize << " bytes" << std::endl;
    
    // Verify decompressed data matches original
    if (std::strcmp(original, decompressed.data()) != 0) {
        std::cerr << "Decompressed data doesn't match original!" << std::endl;
        return 1;
    }
    
    std::cout << "Decompressed data matches original: \"" << decompressed.data() << "\"" << std::endl;
    
    // Test 3: Test compression context
    ZSTD_CCtx* cctx = ZSTD_createCCtx();
    if (!cctx) {
        std::cerr << "Failed to create compression context" << std::endl;
        return 1;
    }
    std::cout << "Compression context created successfully" << std::endl;
    ZSTD_freeCCtx(cctx);
    
    // Test 4: Test decompression context
    ZSTD_DCtx* dctx = ZSTD_createDCtx();
    if (!dctx) {
        std::cerr << "Failed to create decompression context" << std::endl;
        return 1;
    }
    std::cout << "Decompression context created successfully" << std::endl;
    ZSTD_freeDCtx(dctx);
    
#ifdef TEST_THREADS
    // Test 5: compression with worker threads (threaded flavor only)
    {
        std::vector<char> input(4 << 20);
        for (size_t i = 0; i < input.size(); ++i) input[i] = static_cast<char>((i * 31) % 97);
        std::vector<char> out(ZSTD_compressBound(input.size()));
        ZSTD_CCtx* mt = ZSTD_createCCtx();
        size_t r = ZSTD_CCtx_setParameter(mt, ZSTD_c_nbWorkers, 2);
        if (ZSTD_isError(r)) {
            std::cerr << "Library has no multi-threading: " << ZSTD_getErrorName(r) << std::endl;
            return 1;
        }
        size_t n = ZSTD_compress2(mt, out.data(), out.size(), input.data(), input.size());
        ZSTD_freeCCtx(mt);
        std::vector<char> back(input.size());
        if (ZSTD_isError(n) || ZSTD_decompress(back.data(), back.size(), out.data(), n) != input.size() || back != input) {
            std::cerr << "Multi-threaded round trip failed" << std::endl;
            return 1;
        }
        std::cout << "Compressed " << input.size() << " bytes with 2 worker threads to " << n << std::endl;
    }
#endif

    std::cout << "\nAll tests passed!" << std::endl;
    return 0;
}
