/* Encodes a few frames of a moving picture with VP8 and VP9, decodes them and
   compares with the picture. With -DTHREADS again with several threads. */
#include <errno.h>
#include <math.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <vpx/vp8cx.h>
#include <vpx/vp8dx.h>
#include <vpx/vpx_decoder.h>
#include <vpx/vpx_encoder.h>

#define CHECK(condition)                                    \
    if (!(condition)) {                                     \
        printf("FAIL line %d: %s\n", __LINE__, #condition); \
        exit(1);                                            \
    }

/* wide enough for two tile columns (VP9 has one thread per tile column) */
#define W 640
#define H 256
#define FRAMES 5

static int started, may_start = 1000;

#ifdef THREADS
int __real_pthread_create(pthread_t *, const pthread_attr_t *, void *(*)(void *), void *);
int __wrap_pthread_create(pthread_t *t, const pthread_attr_t *a, void *(*f)(void *), void *arg) {
    if (started >= may_start) return EAGAIN; /* as with an empty pool */
    int rc = __real_pthread_create(t, a, f, arg);
    if (rc == 0) ++started;
    return rc;
}
#endif

typedef struct {
    unsigned char data[FRAMES][W * H * 2];
    size_t size[FRAMES];
} stream_t;

static void draw(vpx_image_t *img, int frame) {
    for (int p = 0; p < 3; ++p) {
        int w = p ? W / 2 : W, h = p ? H / 2 : H;
        for (int y = 0; y < h; ++y)
            for (int x = 0; x < w; ++x)
                img->planes[p][y * img->stride[p] + x] =
                    (unsigned char)(128 + 60 * sin((x + 3 * frame) / 17.0) * cos(y / 11.0 + p));
    }
}

/* returns 0 if the encoder reports an error */
static int encode(vpx_codec_iface_t *iface, int vp9, int threads, stream_t *stream) {
    vpx_codec_ctx_t codec;
    vpx_codec_enc_cfg_t cfg;
    vpx_image_t *img = vpx_img_alloc(NULL, VPX_IMG_FMT_I420, W, H, 16);
    int ok = 1;

    CHECK(img != NULL);
    CHECK(vpx_codec_enc_config_default(iface, &cfg, 0) == VPX_CODEC_OK);
    cfg.g_w = W;
    cfg.g_h = H;
    cfg.g_timebase.num = 1;
    cfg.g_timebase.den = 30;
    cfg.g_threads = threads;
    cfg.g_lag_in_frames = 0;
    cfg.rc_target_bitrate = 2000;
    if (vpx_codec_enc_init(&codec, iface, &cfg, 0) != VPX_CODEC_OK) {
        vpx_img_free(img);
        return 0;
    }
    CHECK(vpx_codec_control(&codec, VP8E_SET_CPUUSED, 4) == VPX_CODEC_OK);
    if (vp9) CHECK(vpx_codec_control(&codec, VP9E_SET_TILE_COLUMNS, 1) == VPX_CODEC_OK);

    for (int f = 0; f < FRAMES && ok; ++f) {
        const vpx_codec_cx_pkt_t *pkt;
        vpx_codec_iter_t iter = NULL;
        draw(img, f);
        ok = vpx_codec_encode(&codec, img, f, 1, 0, VPX_DL_GOOD_QUALITY) == VPX_CODEC_OK;
        if (!ok) break;
        stream->size[f] = 0;
        while ((pkt = vpx_codec_get_cx_data(&codec, &iter))) {
            if (pkt->kind != VPX_CODEC_CX_FRAME_PKT) continue;
            CHECK(stream->size[f] == 0 && pkt->data.frame.sz <= sizeof(stream->data[f]));
            memcpy(stream->data[f], pkt->data.frame.buf, pkt->data.frame.sz);
            stream->size[f] = pkt->data.frame.sz;
        }
        CHECK(stream->size[f] > 0);
    }
    CHECK(vpx_codec_destroy(&codec) == VPX_CODEC_OK);
    vpx_img_free(img);
    return ok;
}

/* returns the PSNR against the picture; adds up all decoded pixels in *sum */
static double decode(vpx_codec_iface_t *iface, int threads, const stream_t *stream, unsigned *sum) {
    vpx_codec_ctx_t codec;
    vpx_codec_dec_cfg_t cfg = {threads, 0, 0};
    vpx_image_t *want = vpx_img_alloc(NULL, VPX_IMG_FMT_I420, W, H, 16);
    double error = 0;

    *sum = 0;
    CHECK(vpx_codec_dec_init(&codec, iface, &cfg, 0) == VPX_CODEC_OK);
    for (int f = 0; f < FRAMES; ++f) {
        vpx_codec_iter_t iter = NULL;
        CHECK(vpx_codec_decode(&codec, stream->data[f], stream->size[f], NULL, 0) == VPX_CODEC_OK);
        vpx_image_t *img = vpx_codec_get_frame(&codec, &iter);
        CHECK(img && img->d_w == W && img->d_h == H && img->fmt == VPX_IMG_FMT_I420);
        draw(want, f);
        for (int y = 0; y < H; ++y)
            for (int x = 0; x < W; ++x) {
                int value = img->planes[0][y * img->stride[0] + x];
                int d = value - want->planes[0][y * want->stride[0] + x];
                error += d * d;
                *sum = *sum * 31 + value;
            }
    }
    CHECK(vpx_codec_destroy(&codec) == VPX_CODEC_OK);
    vpx_img_free(want);
    return 10 * log10(255.0 * 255.0 * W * H * FRAMES / error);
}

static void test(const char *name, vpx_codec_iface_t *cx, vpx_codec_iface_t *dx, int vp9) {
    static stream_t serial, parallel;
    unsigned sum, sum_parallel;

    started = 0;
    CHECK(encode(cx, vp9, 1, &serial));
    double psnr = decode(dx, 1, &serial, &sum);
    printf("%s: PSNR %.1f\n", name, psnr);
    CHECK(psnr > 35);
    CHECK(started == 0);

#ifdef THREADS
    CHECK(encode(cx, vp9, 2, &parallel));
    printf("%s: encoder started %d thread(s)\n", name, started);
    CHECK(started >= 1);
    started = 0;
    psnr = decode(dx, 2, &parallel, &sum_parallel);
    printf("%s: decoder started %d thread(s), PSNR %.1f\n", name, started, psnr);
    CHECK(started >= 1);
    CHECK(psnr > 35);
    if (vp9) /* the encoder's result does not depend on the threads */
        CHECK(sum_parallel == sum);
    decode(dx, 1, &parallel, &sum);
    CHECK(sum_parallel == sum);

    /* no free thread: an error, and the encoder can be closed */
    started = may_start = 0;
    CHECK(!encode(cx, vp9, 2, &parallel));
    may_start = 1000;
    CHECK(encode(cx, vp9, 2, &parallel));
#endif
}

int main(void) {
    printf("libvpx version: %s\n", vpx_codec_version_str());
    test("VP8", vpx_codec_vp8_cx(), vpx_codec_vp8_dx(), 0);
    test("VP9", vpx_codec_vp9_cx(), vpx_codec_vp9_dx(), 1);
    printf("PASS\n");
    return 0;
}
