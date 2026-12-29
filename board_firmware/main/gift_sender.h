/* The board's half of the link: holds the beacon frames and answers the Flipper. No hardware code here, so
 * tests/ can run it on a PC; main.c supplies the hooks. */
#pragma once
#include "link_proto.h"

#define SENDER_MAX_FRAMES 64
#define SENDER_MIN_MPDU   36 /* management header and the beacon's fixed fields */
#define SENDER_MAX_MPDU   512
#define SENDER_MIN_INTERVAL_US 5000

typedef struct {
    uint8_t board; /* LINK_BOARD_... */
    uint8_t channel;
    uint8_t count;
    uint32_t interval_us;
    uint32_t dwell_us;
    uint8_t* frames[SENDER_MAX_FRAMES];
    uint16_t lengths[SENDER_MAX_FRAMES];
    bool running;
    uint32_t sent;
    uint32_t failed;
    uint16_t sequence;
    uint8_t current;
    int64_t started_us;
    void (*reply)(const uint8_t* data, size_t length);
    bool (*radio_start)(uint8_t channel, const uint8_t mac[6], uint32_t interval_us);
    void (*radio_stop)(void);
} Sender;

void sender_handle(Sender* sender, const LinkParser* message, int64_t now_us);
void sender_stop(Sender* sender);
/* The next beacon to put on the air, stamped with its time and sequence number; NULL when stopped. */
uint8_t* sender_next(Sender* sender, int64_t now_us, size_t* length);
