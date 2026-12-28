/* Puts three packets into pages and takes them out again. */
#include <stdio.h>
#include <string.h>
#include <ogg/ogg.h>

#define CHECK(condition)                                  \
  if (!(condition)) {                                     \
    printf("FAIL line %d: %s\n", __LINE__, #condition);   \
    return 1;                                             \
  }

/* the second one does not fit into one page (at most 65025 bytes) */
static const long sizes[3] = {8, 100000, 300};

static unsigned char value(int packet, long i) { return (unsigned char)(i * 7 + packet); }

int main(void) {
  static unsigned char data[100000];
  ogg_stream_state out, in;
  ogg_sync_state sync;
  ogg_packet op;
  ogg_page og;
  int pages = 0, packets = 0;

  CHECK(ogg_stream_init(&out, 12345) == 0);
  CHECK(ogg_stream_init(&in, 12345) == 0);
  CHECK(ogg_sync_init(&sync) == 0);

  for (int p = 0; p < 3; ++p) {
    for (long i = 0; i < sizes[p]; ++i) data[i] = value(p, i);
    memset(&op, 0, sizeof(op));
    op.packet = data;
    op.bytes = sizes[p];
    op.b_o_s = p == 0;
    op.e_o_s = p == 2;
    op.granulepos = p;
    op.packetno = p;
    CHECK(ogg_stream_packetin(&out, &op) == 0);
  }

  while (ogg_stream_flush(&out, &og)) {
    char *buffer = ogg_sync_buffer(&sync, og.header_len + og.body_len);
    CHECK(buffer != NULL);
    memcpy(buffer, og.header, og.header_len);
    memcpy(buffer + og.header_len, og.body, og.body_len);
    CHECK(ogg_sync_wrote(&sync, og.header_len + og.body_len) == 0);
  }

  /* checks the checksum of each page */
  while (ogg_sync_pageout(&sync, &og) == 1) {
    ++pages;
    CHECK(ogg_page_serialno(&og) == 12345);
    CHECK(ogg_stream_pagein(&in, &og) == 0);
    while (ogg_stream_packetout(&in, &op) == 1) {
      CHECK(packets < 3);
      CHECK(op.bytes == sizes[packets]);
      for (long i = 0; i < op.bytes; ++i) CHECK(op.packet[i] == value(packets, i));
      ++packets;
    }
  }
  CHECK(packets == 3);
  CHECK(pages >= 3);

  ogg_stream_clear(&out);
  ogg_stream_clear(&in);
  ogg_sync_clear(&sync);
  printf("ogg ok: %d packets in %d pages\n", packets, pages);
  return 0;
}
