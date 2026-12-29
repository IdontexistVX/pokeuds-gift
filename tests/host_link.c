/* The app's link code talking to the board's sender on a PC. argv[1]: a pack. Prints each beacon "sent" as
 * "<time us> <hex>" for test_gift.py to decode with PokeUDS's own beacon parser. */
#include "../board_firmware/main/gift_sender.h"
#include "../flipper_app/gift_pack.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static LinkParser to_board, to_app;
static int answers;
static bool radio_on;
static uint8_t radio_channel, radio_mac[6];

static void on_reply(const uint8_t* d, size_t n) {
    for(size_t i = 0; i < n; i++) answers += link_feed(&to_app, d[i]);
}
static bool r_start(uint8_t channel, const uint8_t mac[6], uint32_t us) {
    (void)us;
    radio_on = true;
    radio_channel = channel;
    memcpy(radio_mac, mac, 6);
    return true;
}
static void r_stop(void) { radio_on = false; }

static Sender s = {.reply = on_reply, .radio_start = r_start, .radio_stop = r_stop};

/* Sends one message with noise before it; returns the ACK's error. */
static int say(uint8_t type, const uint8_t* p, size_t n, int64_t now) {
    static uint8_t out[LINK_MAX_PAYLOAD + LINK_OVERHEAD + 8] = "ESP\xA5\xA5";
    const size_t size = link_encode(out + 4, type, p, n);
    answers = 0;
    for(size_t i = 0; i < size + 4; i++)
        if(link_feed(&to_board, out[i])) sender_handle(&s, &to_board, now);
    assert(answers == 1);
    return to_app.type == LINK_ACK ? (assert(to_app.payload[0] == type), to_app.payload[1]) : 0;
}

int main(int argc, char** argv) {
    assert(argc == 2);
    static uint8_t file[65536];
    FILE* f = fopen(argv[1], "rb");
    assert(f);
    const size_t size = fread(file, 1, sizeof(file), f);
    fclose(f);
    PackHeader h;
    assert(pack_parse_header(file, size, &h));
    assert(pack_crc32(pack_crc32(0, file, 100), file + 100, size - 104) == link_get_u32(file + size - 4));

    say(LINK_HELLO, NULL, 0, 0);
    assert(to_app.type == LINK_INFO && to_app.payload[0] == LINK_PROTO);
    assert(to_app.length == 3); /* what the released ESP32 firmware answers */
    s.board = LINK_BOARD_BW16;
    say(LINK_HELLO, NULL, 0, 0);
    assert(to_app.type == LINK_INFO && to_app.length == 4 && to_app.payload[0] == LINK_PROTO);
    assert(to_app.payload[3] == LINK_BOARD_BW16);
    assert(say(LINK_START, NULL, 0, 0) == LINK_ERR_STATE);
    uint8_t begin[10] = {h.channel, h.frame_count};
    link_put_u32(begin + 2, h.interval_us);
    link_put_u32(begin + 6, h.dwell_us);
    assert(say(LINK_BEGIN, begin, 10, 0) == LINK_OK);
    assert(say(LINK_START, NULL, 0, 0) == LINK_ERR_STATE); /* frames still missing */
    const uint8_t* p = file + PACK_HEADER_SIZE;
    for(int i = 0; i < h.frame_count; i++) {
        const size_t n = p[0] | p[1] << 8;
        uint8_t m[1 + PACK_MAX_MPDU];
        m[0] = (uint8_t)i;
        memcpy(m + 1, p + 2, n);
        assert(say(LINK_FRAME, m, n + 1, 0) == LINK_OK);
        if(!i) {
            m[1] = 0xC0; /* a deauthentication frame is refused */
            assert(say(LINK_FRAME, m, n + 1, 0) == LINK_ERR_ARG);
        }
        p += 2 + n;
    }
    assert(p == file + size - 4);
    assert(say(LINK_START, NULL, 0, 1000) == LINK_OK && radio_on && radio_channel == h.channel);
    for(int64_t t = 1000; t < 1000 + 4 * (int64_t)h.dwell_us * h.frame_count; t += h.interval_us) {
        size_t n;
        const uint8_t* b = sender_next(&s, t, &n);
        assert(b && !memcmp(b + 10, radio_mac, 6));
        printf("%lld ", (long long)t);
        for(size_t i = 0; i < n; i++) printf("%02x", b[i]);
        puts("");
    }
    say(LINK_PING, NULL, 0, 0);
    assert(to_app.type == LINK_STATUS && to_app.payload[0] == 1);
    assert(say(LINK_STOP, NULL, 0, 0) == LINK_OK && !radio_on);
    size_t n;
    assert(!sender_next(&s, 0, &n));

    /* A damaged message is dropped, and the next one is read. */
    uint8_t bad[LINK_OVERHEAD];
    link_encode(bad, LINK_PING, NULL, 0);
    bad[5] ^= 1;
    for(size_t i = 0; i < sizeof(bad); i++) assert(!link_feed(&to_board, bad[i]));
    say(LINK_PING, NULL, 0, 0);
    return 0;
}
