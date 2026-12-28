// Encodes and decodes an image. With threads (TEST_THREADS) also with
// libwebp's worker threads, which must give the same result as without.
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <webp/decode.h>
#include <webp/encode.h>

#define SIZE 512
static uint8_t image[SIZE * SIZE * 3];
static uint8_t decoded[2][SIZE * SIZE * 3];

#define CHECK(condition) \
    if (!(condition)) { fprintf(stderr, "failed: %s\n", #condition); exit(1); }

// every thread libwebp starts is counted (linked with --wrap=pthread_create)
static int threads_started = 0;
int __real_pthread_create(pthread_t*, const pthread_attr_t*, void* (*)(void*), void*);
int __wrap_pthread_create(pthread_t* thread, const pthread_attr_t* attr, void* (*start)(void*), void* arg)
{
    ++threads_started;
    return __real_pthread_create(thread, attr, start, arg);
}

static void encode(int threads, WebPMemoryWriter* out)
{
    WebPConfig config;
    WebPPicture picture;
    CHECK(WebPConfigInit(&config) && WebPPictureInit(&picture));
    config.thread_level = threads;
    picture.width = picture.height = SIZE;
    WebPMemoryWriterInit(out);
    picture.writer = WebPMemoryWrite;
    picture.custom_ptr = out;
    CHECK(WebPPictureImportRGB(&picture, image, SIZE * 3));
    CHECK(WebPEncode(&config, &picture));
    WebPPictureFree(&picture);
}

static void decode(int threads, const WebPMemoryWriter* in, uint8_t* out)
{
    WebPDecoderConfig config;
    CHECK(WebPInitDecoderConfig(&config));
    config.options.use_threads = threads;
    config.output.colorspace = MODE_RGB;
    config.output.is_external_memory = 1;
    config.output.u.RGBA.rgba = out;
    config.output.u.RGBA.stride = SIZE * 3;
    config.output.u.RGBA.size = SIZE * SIZE * 3;
    CHECK(WebPDecode(in->mem, in->size, &config) == VP8_STATUS_OK);
}

int main(void)
{
    threads_started = 0;  // (-sPROXY_TO_PTHREAD started one for main)

    for (int y = 0; y < SIZE; ++y)
        for (int x = 0; x < SIZE; ++x)
        {
            uint8_t* pixel = image + 3 * (y * SIZE + x);
            pixel[0] = x / 2;
            pixel[1] = y / 2;
            pixel[2] = (x * y) >> 10;
        }

    uint8_t* data;
    int width, height;
    size_t size = WebPEncodeLosslessRGB(image, SIZE, SIZE, SIZE * 3, &data);
    CHECK(size > 0);
    uint8_t* back = WebPDecodeRGB(data, size, &width, &height);
    CHECK(back && width == SIZE && height == SIZE && !memcmp(back, image, sizeof image));
    printf("lossless: %zu bytes, same image\n", size);

    WebPMemoryWriter serial;
    encode(0, &serial);
    decode(0, &serial, decoded[0]);
    double error = 0;
    for (size_t i = 0; i < sizeof image; ++i) error += abs(image[i] - decoded[0][i]);
    error /= sizeof image;
    printf("lossy: %zu bytes, mean error %.2f\n", serial.size, error);
    CHECK(error < 5);
    CHECK(threads_started == 0);

#ifdef TEST_THREADS
    WebPMemoryWriter threaded;
    encode(1, &threaded);
    int encoder_threads = threads_started;
    CHECK(encoder_threads > 0);
    CHECK(threaded.size == serial.size && !memcmp(threaded.mem, serial.mem, serial.size));
    decode(1, &serial, decoded[1]);
    CHECK(threads_started > encoder_threads);
    CHECK(!memcmp(decoded[0], decoded[1], sizeof decoded[0]));
    printf("same with threads: %d in the encoder, %d in the decoder\n",
           encoder_threads, threads_started - encoder_threads);
#endif
    return 0;
}
