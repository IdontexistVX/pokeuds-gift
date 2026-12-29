#include "gift_sender.h"
#include <stdlib.h>
#include <string.h>

static void reply(Sender* s, uint8_t type, const uint8_t* payload, size_t length) {
    uint8_t out[32 + LINK_OVERHEAD];
    s->reply(out, link_encode(out, type, payload, length));
}

void sender_stop(Sender* s) {
    if(s->running) {
        s->radio_stop(); /* returns once no beacon is being sent, so frames may be freed after it */
        s->running = false;
    }
}

static void clear(Sender* s) {
    for(int i = 0; i < SENDER_MAX_FRAMES; i++) {
        free(s->frames[i]);
        s->frames[i] = NULL;
    }
    s->count = 0;
}

static uint8_t begin(Sender* s, const uint8_t* p, size_t length) {
    if(length != 10) return LINK_ERR_ARG;
    const uint32_t interval = link_get_u32(p + 2), dwell = link_get_u32(p + 6);
    if(p[0] < 1 || p[0] > 13 || p[1] < 1 || p[1] > SENDER_MAX_FRAMES || interval < SENDER_MIN_INTERVAL_US ||
       dwell < interval)
        return LINK_ERR_ARG;
    sender_stop(s);
    clear(s);
    s->channel = p[0];
    s->count = p[1];
    s->interval_us = interval;
    s->dwell_us = dwell;
    return LINK_OK;
}

static uint8_t frame(Sender* s, const uint8_t* p, size_t length) {
    if(s->running) return LINK_ERR_STATE;
    if(length < 1 + SENDER_MIN_MPDU || length > 1 + SENDER_MAX_MPDU || p[0] >= s->count) return LINK_ERR_ARG;
    if(p[1] != 0x80 || p[2] != 0x00) return LINK_ERR_ARG; /* beacons only */
    uint8_t* copy = malloc(length - 1);
    if(!copy) return LINK_ERR_MEMORY;
    memcpy(copy, p + 1, length - 1);
    free(s->frames[p[0]]);
    s->frames[p[0]] = copy;
    s->lengths[p[0]] = (uint16_t)(length - 1);
    return LINK_OK;
}

static uint8_t start(Sender* s, int64_t now) {
    if(s->running) return LINK_OK;
    if(!s->count) return LINK_ERR_STATE;
    for(int i = 0; i < s->count; i++)
        if(!s->frames[i]) return LINK_ERR_STATE;
    s->sent = s->failed = 0;
    s->sequence = 0;
    s->current = 0;
    s->started_us = now;
    s->running = true; /* before the radio: its first beacon asks sender_next */
    if(!s->radio_start(s->channel, s->frames[0] + 10, s->interval_us)) {
        s->running = false;
        return LINK_ERR_RADIO;
    }
    return LINK_OK;
}

void sender_handle(Sender* s, const LinkParser* m, int64_t now) {
    uint8_t error;
    switch(m->type) {
    case LINK_HELLO: {
        const uint8_t info[4] = {LINK_PROTO, 1, 0, s->board};
        reply(s, LINK_INFO, info, s->board ? 4 : 3); /* the ESP32 board's firmware never said which it is */
        return;
    }
    case LINK_PING: {
        uint8_t status[10] = {s->running, s->current};
        link_put_u32(status + 2, s->sent);
        link_put_u32(status + 6, s->failed);
        reply(s, LINK_STATUS, status, sizeof(status));
        return;
    }
    case LINK_BEGIN: error = begin(s, m->payload, m->length); break;
    case LINK_FRAME: error = frame(s, m->payload, m->length); break;
    case LINK_START: error = start(s, now); break;
    case LINK_STOP: sender_stop(s); error = LINK_OK; break;
    default: error = LINK_ERR_ARG; break;
    }
    const uint8_t ack[2] = {m->type, error};
    reply(s, LINK_ACK, ack, sizeof(ack));
}

uint8_t* sender_next(Sender* s, int64_t now, size_t* length) {
    if(!s->running) return NULL;
    s->current = (uint8_t)(((uint64_t)(now - s->started_us) / s->dwell_us) % s->count);
    uint8_t* mpdu = s->frames[s->current];
    const uint16_t control = (uint16_t)((s->sequence++ & 0x0FFF) << 4);
    mpdu[22] = (uint8_t)control;
    mpdu[23] = (uint8_t)(control >> 8);
    for(int i = 0; i < 8; i++) mpdu[24 + i] = (uint8_t)((uint64_t)now >> (8 * i));
    *length = s->lengths[s->current];
    return mpdu;
}
