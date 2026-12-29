/* Encodes one second of two tones, decodes it and compares. */
#include <math.h>
#include <stdio.h>
#include <opus/opus.h>

#define CHECK(condition)                                  \
  if (!(condition)) {                                     \
    printf("FAIL line %d: %s\n", __LINE__, #condition);   \
    return 1;                                             \
  }

#define RATE 48000
#define FRAME 960 /* 20 ms */
#define FRAMES 50

static float tone(int channel, long i) {
  return i < 0 ? 0 : 0.5f * sinf(2 * (float)M_PI * (channel ? 880 : 440) * i / RATE);
}

int main(void) {
  int err;
  opus_int32 delay, bytes = 0;
  double error = 0;
  long compared = 0;

  OpusEncoder *enc = opus_encoder_create(RATE, 2, OPUS_APPLICATION_AUDIO, &err);
  CHECK(err == OPUS_OK && enc != NULL);
  CHECK(opus_encoder_ctl(enc, OPUS_SET_BITRATE(96000)) == OPUS_OK);
  CHECK(opus_encoder_ctl(enc, OPUS_GET_LOOKAHEAD(&delay)) == OPUS_OK);
  OpusDecoder *dec = opus_decoder_create(RATE, 2, &err);
  CHECK(err == OPUS_OK && dec != NULL);

  for (int f = 0; f < FRAMES; ++f) {
    float in[2 * FRAME], out[2 * FRAME];
    unsigned char packet[4000];
    for (int i = 0; i < FRAME; ++i)
      for (int c = 0; c < 2; ++c) in[2 * i + c] = tone(c, (long)f * FRAME + i);
    opus_int32 size = opus_encode_float(enc, in, FRAME, packet, sizeof(packet));
    CHECK(size > 2);
    bytes += size;
    CHECK(opus_decode_float(dec, packet, size, out, FRAME, 0) == FRAME);
    if (f < 5) continue; /* the codec needs a moment to settle */
    for (int i = 0; i < FRAME; ++i)
      for (int c = 0; c < 2; ++c) {
        double d = out[2 * i + c] - tone(c, (long)f * FRAME + i - delay);
        error += d * d;
        ++compared;
      }
  }
  opus_encoder_destroy(enc);
  opus_decoder_destroy(dec);

  error = sqrt(error / compared);
  printf("%s: %d bytes, error %.4f\n", opus_get_version_string(), (int)bytes, error);
  CHECK(bytes < 20000); /* 96 kbit/s are 12000 */
  CHECK(error < 0.05);  /* the tones have 0.35 */
  printf("opus ok\n");
  return 0;
}
