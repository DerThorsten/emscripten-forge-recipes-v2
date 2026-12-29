/* Encodes a few frames of a moving picture and checks x264's own comparison
   (PSNR) of the reconstructed frames with it. With -DTHREADS also with slice
   threads, frame threads and the lookahead thread. */
#include <errno.h>
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <x264.h>

#define CHECK(condition)                                    \
    if (!(condition)) {                                     \
        printf("FAIL line %d: %s\n", __LINE__, #condition); \
        exit(1);                                            \
    }

#define W 320
#define H 256
#define FRAMES 12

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
    uint8_t data[1000000];
    int size, frames;
    double psnr[FRAMES];
} stream_t;

static void draw(x264_picture_t *pic, int frame) {
    for (int p = 0; p < 3; ++p) {
        int w = p ? W / 2 : W, h = p ? H / 2 : H;
        for (int y = 0; y < h; ++y)
            for (int x = 0; x < w; ++x)
                pic->img.plane[p][y * pic->img.i_stride[p] + x] =
                    (uint8_t)(128 + 60 * sin((x + 3 * frame) / 17.0) * cos(y / 11.0 + p));
    }
}

static void add(stream_t *stream, x264_nal_t *nals, int size, const x264_picture_t *out) {
    CHECK(size >= 0);
    if (size == 0) return;
    CHECK(stream->size + size <= (int)sizeof(stream->data));
    /* the payloads of all NAL units are one after the other in memory */
    memcpy(stream->data + stream->size, nals[0].p_payload, size);
    stream->size += size;
    CHECK(stream->frames < FRAMES);
    stream->psnr[stream->frames++] = out->prop.f_psnr_avg;
    CHECK(out->prop.f_psnr[0] > 35);
}

/* returns 0 if the encoder cannot be opened; preset "zerolatency" with slices,
   "medium" (B-frames, lookahead) without */
static int encode(int threads, int slices, stream_t *stream) {
    x264_param_t param;
    x264_picture_t pic, out;
    x264_nal_t *nals;
    int n;

    CHECK(x264_param_default_preset(&param, slices ? "veryfast" : "medium",
                                    slices ? "zerolatency" : NULL) == 0);
    param.i_width = W;
    param.i_height = H;
    param.i_csp = X264_CSP_I420;
    param.i_log_level = X264_LOG_INFO; /* else no PSNR is computed */
    param.i_threads = threads;
    param.b_sliced_threads = slices && threads > 1;
    param.i_slice_count = slices;
    /* slice threads do not filter across the border of the slices, one thread
       does: without the filter both must give the same pictures */
    if (slices) param.b_deblocking_filter = 0;
    param.i_fps_num = 25;
    param.i_fps_den = 1;
    param.rc.i_rc_method = X264_RC_CQP;
    param.rc.i_qp_constant = 23;
    param.analyse.b_psnr = 1;
    param.analyse.b_psy = 0; /* as "--tune psnr" */
    param.rc.i_aq_mode = X264_AQ_NONE;

    x264_t *enc = x264_encoder_open(&param);
    if (!enc) return 0;
    CHECK(x264_picture_alloc(&pic, X264_CSP_I420, W, H) == 0);
    stream->size = stream->frames = 0;
    for (int f = 0; f < FRAMES; ++f) {
        draw(&pic, f);
        pic.i_pts = f;
        int size = x264_encoder_encode(enc, &nals, &n, &pic, &out);
        add(stream, nals, size, &out);
    }
    while (x264_encoder_delayed_frames(enc)) {
        int size = x264_encoder_encode(enc, &nals, &n, NULL, &out);
        add(stream, nals, size, &out);
    }
    x264_picture_clean(&pic);
    x264_encoder_close(enc);
    CHECK(stream->frames == FRAMES);
    return 1;
}

static int same(const stream_t *a, const stream_t *b) {
    return a->size == b->size && memcmp(a->data, b->data, a->size) == 0;
}

int main(void) {
    static stream_t serial, sliced, a, b;

    CHECK(encode(1, 0, &serial));
    CHECK(encode(1, 2, &sliced));
    CHECK(started == 0);
    printf("x264 %s: %d and %d bytes\n", X264_POINTVER, serial.size, sliced.size);

#ifdef THREADS
    /* two threads encode the two slices of each frame (and two the lookahead) */
    CHECK(encode(2, 2, &a));
    printf("slice threads: %d started, %d bytes\n", started, a.size);
    CHECK(started >= 2);
    /* (not the same bytes: the stream has the settings as text) */
    CHECK(memcmp(a.psnr, sliced.psnr, sizeof(a.psnr)) == 0);
    CHECK(encode(2, 2, &b));
    CHECK(same(&a, &b));

    /* three frames at a time and the lookahead thread: what x264 takes by
       itself with 2 cores. The result differs a little from the one of one
       thread, but is always the same */
    started = 0;
    CHECK(encode(3, 0, &a));
    printf("frame threads: %d started, %d bytes\n", started, a.size);
    CHECK(started == 4);
    CHECK(encode(3, 0, &b));
    CHECK(same(&a, &b));
    CHECK(abs(a.size - serial.size) < serial.size / 10);

    /* not enough free threads: an error, and the threads that did start end
       (else there are none left for the last call) */
    for (int i = 0; i < 6; ++i) {
        started = 0;
        may_start = i % 4;
        CHECK(!encode(3, 0, &b));
    }
    may_start = 1000;
    CHECK(encode(3, 0, &b));
    CHECK(same(&a, &b));
#endif
    printf("PASS\n");
    return 0;
}
