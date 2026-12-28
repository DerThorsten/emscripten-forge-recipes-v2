/* Encodes one second of two tones to an Ogg Vorbis stream in memory, decodes
   it with vorbisfile and compares. */
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <vorbis/codec.h>
#include <vorbis/vorbisenc.h>
#include <vorbis/vorbisfile.h>

#define CHECK(condition)                                  \
  if (!(condition)) {                                     \
    printf("FAIL line %d: %s\n", __LINE__, #condition);   \
    return 1;                                             \
  }

#define RATE 44100

static unsigned char stream[1000000];
static size_t stream_size, stream_pos;

static float tone(int channel, long i) {
  return 0.5f * sinf(2 * (float)M_PI * (channel ? 880 : 440) * i / RATE);
}

static void write_page(const ogg_page *og) {
  memcpy(stream + stream_size, og->header, og->header_len);
  stream_size += og->header_len;
  memcpy(stream + stream_size, og->body, og->body_len);
  stream_size += og->body_len;
}

static size_t read_stream(void *to, size_t size, size_t n, void *source) {
  size_t bytes = size * n;
  if (bytes > stream_size - stream_pos) bytes = stream_size - stream_pos;
  memcpy(to, stream + stream_pos, bytes);
  stream_pos += bytes;
  return bytes / size;
}

static int encode(void) {
  vorbis_info vi;
  vorbis_comment vc;
  vorbis_dsp_state vd;
  vorbis_block vb;
  ogg_stream_state os;
  ogg_packet op, comment, code;
  ogg_page og;

  vorbis_info_init(&vi);
  CHECK(vorbis_encode_init_vbr(&vi, 2, RATE, 0.5f) == 0);
  vorbis_comment_init(&vc);
  vorbis_comment_add_tag(&vc, "TITLE", "two tones");
  CHECK(vorbis_analysis_init(&vd, &vi) == 0);
  CHECK(vorbis_block_init(&vd, &vb) == 0);
  CHECK(ogg_stream_init(&os, 1) == 0);
  CHECK(vorbis_analysis_headerout(&vd, &vc, &op, &comment, &code) == 0);
  ogg_stream_packetin(&os, &op);
  ogg_stream_packetin(&os, &comment);
  ogg_stream_packetin(&os, &code);
  while (ogg_stream_flush(&os, &og)) write_page(&og);

  for (long start = 0; start <= RATE; start += 1050) {
    long n = start < RATE ? 1050 : 0; /* 0: the end of the stream */
    if (n) {
      float **buffer = vorbis_analysis_buffer(&vd, n);
      for (int c = 0; c < 2; ++c)
        for (long i = 0; i < n; ++i) buffer[c][i] = tone(c, start + i);
    }
    vorbis_analysis_wrote(&vd, n);
    while (vorbis_analysis_blockout(&vd, &vb) == 1) {
      vorbis_analysis(&vb, NULL);
      vorbis_bitrate_addblock(&vb);
      while (vorbis_bitrate_flushpacket(&vd, &op)) ogg_stream_packetin(&os, &op);
    }
    while (ogg_stream_pageout(&os, &og)) write_page(&og);
  }
  while (ogg_stream_flush(&os, &og)) write_page(&og);

  ogg_stream_clear(&os);
  vorbis_block_clear(&vb);
  vorbis_dsp_clear(&vd);
  vorbis_comment_clear(&vc);
  vorbis_info_clear(&vi);
  return 0;
}

int main(void) {
  OggVorbis_File vf;
  ov_callbacks callbacks = {read_stream, NULL, NULL, NULL};
  float **pcm;
  long total = 0, n;
  int section;
  double error = 0;

  if (encode()) return 1;
  CHECK(stream_size > 1000 && stream_size < 2 * 2 * RATE / 4);

  CHECK(ov_open_callbacks(&vf, &vf, NULL, 0, callbacks) == 0);
  CHECK(ov_info(&vf, -1)->channels == 2);
  CHECK(ov_info(&vf, -1)->rate == RATE);
  CHECK(strcmp(vorbis_comment_query(ov_comment(&vf, -1), "TITLE", 0), "two tones") == 0);
  while ((n = ov_read_float(&vf, &pcm, 4096, &section)) > 0) {
    for (int c = 0; c < 2; ++c)
      for (long i = 0; i < n; ++i) {
        double d = pcm[c][i] - tone(c, total + i);
        error += d * d;
      }
    total += n;
  }
  CHECK(n == 0);
  CHECK(total == RATE);
  error = sqrt(error / (2 * total));
  CHECK(error < 0.02); /* the tones have 0.35 */
  ov_clear(&vf);
  printf("vorbis ok: %s, %ld samples in %zu bytes, error %.4f\n",
         vorbis_version_string(), total, stream_size, error);
  return 0;
}
