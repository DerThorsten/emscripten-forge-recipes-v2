// Writes and reads an image with several compressions. With threads
// (TEST_THREADS) also with openexr's thread pool: the file must be the same.
#include <OpenEXR/ImfArray.h>
#include <OpenEXR/ImfRgbaFile.h>
#include <OpenEXR/ImfThreading.h>

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <pthread.h>
#include <string>

#define CHECK(condition) \
    if (!(condition)) { std::fprintf(stderr, "failed: %s\n", #condition); std::exit(1); }

// every thread openexr starts is counted (linked with --wrap=pthread_create)
static int threads_started = 0;
extern "C" int __real_pthread_create(pthread_t*, const pthread_attr_t*, void* (*)(void*), void*);
extern "C" int __wrap_pthread_create(pthread_t* thread, const pthread_attr_t* attr, void* (*start)(void*), void* arg)
{
    ++threads_started;
    return __real_pthread_create(thread, attr, start, arg);
}

const int width = 200, height = 600;

// writes the image, reads it back, and returns the content of the file
std::string round_trip(Imf::Compression compression)
{
    Imf::Array2D<Imf::Rgba> image(height, width), back(height, width);
    for (int y = 0; y < height; ++y)
        for (int x = 0; x < width; ++x)
            image[y][x] = Imf::Rgba(x / 256.f, y / 512.f, (x * y % 97) / 128.f, 1.f);
    {
        Imf::RgbaOutputFile file("image.exr", width, height, Imf::WRITE_RGBA, 1, Imath::V2f(0, 0), 1,
                                 Imf::INCREASING_Y, compression);
        file.setFrameBuffer(&image[0][0], 1, width);
        file.writePixels(height);
    }
    {
        Imf::RgbaInputFile file("image.exr");
        CHECK(file.compression() == compression);
        file.setFrameBuffer(&back[0][0], 1, width);
        file.readPixels(0, height - 1);
    }
    for (int y = 0; y < height; ++y)
        for (int x = 0; x < width; ++x)
            CHECK(image[y][x].r == back[y][x].r && image[y][x].g == back[y][x].g &&
                  image[y][x].b == back[y][x].b && image[y][x].a == back[y][x].a);
    std::ifstream file("image.exr", std::ios::binary);
    return {std::istreambuf_iterator<char>(file), {}};
}

int main()
{
    threads_started = 0;  // (-sPROXY_TO_PTHREAD started one for main)
    const Imf::Compression compressions[] = {Imf::ZIP_COMPRESSION, Imf::PIZ_COMPRESSION, Imf::ZSTD_COMPRESSION};
    const char* names[] = {"zip", "piz", "zstd"};
    for (int i = 0; i < 3; ++i)
    {
        Imf::setGlobalThreadCount(0);
        std::string serial = round_trip(compressions[i]);
        CHECK(serial.size() > 0 && serial.size() < width * height * 8);
        CHECK(threads_started == 0);
#ifdef TEST_THREADS
        Imf::setGlobalThreadCount(2);
        CHECK(Imf::globalThreadCount() == 2 && threads_started == 2);
        CHECK(round_trip(compressions[i]) == serial);
        Imf::setGlobalThreadCount(0);
        threads_started = 0;
        std::printf("%s with two threads: same file\n", names[i]);
#endif
        std::printf("%s: ok, %zu bytes\n", names[i], serial.size());
    }
    return 0;
}
