/* BW16 (RTL8720DN) firmware for the PokeUDS Gift app: the same job as board_firmware/ does on the ESP32-S2 board.
 * Takes ready-made beacons from the Flipper and repeats them on one 2.4 GHz channel. It receives nothing and joins nothing.
 *
 * It listens on both serial ports, and answers on the one the Flipper used:
 *   PB1 (TX) / PB2 (RX)          "Serial1"
 *   PA7 (TX) / PA8 (RX)          the log port, also used for flashing
 *
 * A second firmware may share the chip, if the boot stage was set up for it: when its app says "HELLO", this one
 * restarts the chip into it. On any other board that does nothing. It runs until the power goes; this one is always what a powered-up board starts.
 * Build with tools/build_bw16.sh, which puts the shared files beside this one. */
extern "C" {
#include "gift_sender.h"
#include "rtl8721d.h"
#include "serial_api.h"
#include "wifi_conf.h"
#include "wifi_util.h"
void LwIP_Init(void); /* its header does not compile as C++ */
}

#define RING_SIZE 2048 /* a power of two; longer than any message, which must fit while the radio starts */
#define SILENCE_US 6000000 /* stop when the Flipper app is gone (it pings every second) */

#define SECOND_FIRMWARE 0x08206000
#define BOOT_HOOK       0x080010E8 /* the first boot stage's OTASelectHook, */
#define BOOT_HOOK_CODE  0x080011A1 /* and the routine that reads the mark below */
#define SWITCH_MAGIC    0x35474F21 /* in backup register 5, which outlives a restart but not a power cut */

typedef struct {
    serial_t serial;
    LinkParser parser;
    uint8_t hello; /* how much of "HELLO\n" was heard */
    volatile uint16_t head, tail;
    uint8_t ring[RING_SIZE];
} Port;

static Port ports[2];
static Port* answer_to = &ports[0];
static Sender sender;
static int64_t next_beacon;

/* micros() as 64 bits; called far more often than it wraps (71 minutes). */
static int64_t now_us(void) {
    static uint32_t last;
    static int64_t total;
    const uint32_t now = micros();
    total += (uint32_t)(now - last);
    last = now;
    return total;
}

static void on_byte(uint32_t id, SerialIrq event) {
    Port* port = (Port*)id;
    if(event != RxIrq) return;
    while(serial_readable(&port->serial)) {
        const uint8_t byte = (uint8_t)serial_getc(&port->serial);
        const uint16_t next = (port->head + 1) % RING_SIZE;
        if(next == port->tail) continue; /* full: the message fails its CRC and is sent again */
        port->ring[port->head] = byte;
        port->head = next;
    }
}

static void open_port(Port* port, PinName tx, PinName rx) {
    serial_init(&port->serial, tx, rx);
    serial_format(&port->serial, 8, ParityNone, 1);
    serial_baud(&port->serial, LINK_BAUD);
    PAD_PullCtrl(rx, GPIO_PuPd_UP); /* the unused port must not hear noise */
    serial_irq_handler(&port->serial, on_byte, (uint32_t)port);
    serial_irq_set(&port->serial, RxIrq, 1);
}

static void reply(const uint8_t* data, size_t length) {
    while(length--) serial_putc(&answer_to->serial, *data++);
}

static bool radio_start(uint8_t channel, const uint8_t mac[6], uint32_t interval_us) {
    (void)interval_us;
    digitalWrite(LED_R, LOW);
    wifi_change_mac_address_from_ram(0, (u8*)mac); /* a nicety: the beacons carry the address themselves */
    /* Power saving would switch the radio off between beacons. */
    if(wifi_disable_powersave() < 0 || wifi_set_channel(channel) < 0) {
        digitalWrite(LED_R, HIGH);
        return false;
    }
    next_beacon = now_us();
    digitalWrite(LED_G, HIGH);
    return true;
}

static void radio_stop(void) {
    digitalWrite(LED_G, LOW);
}

static void beacon_tick(int64_t now) {
    if(!sender.running || now < next_beacon) return;
    next_beacon += sender.interval_us;
    if(next_beacon <= now) next_beacon = now + sender.interval_us; /* fell behind: no burst to catch up */
    size_t length;
    const uint8_t* mpdu = sender_next(&sender, now, &length);
    if(!mpdu) return;
    /* The driver copies the frame and puts its own sequence number in. */
    if(wext_send_mgnt(WLAN0_NAME, (char*)mpdu, (uint16_t)length, 0) == 0)
        sender.sent++;
    else
        sender.failed++;
}

static void start_second_firmware(void) {
    if(HAL_READ32(BOOT_HOOK, 0) != BOOT_HOOK_CODE || HAL_READ32(SECOND_FIRMWARE, 0) != 0x35393138 ||
       HAL_READ32(SECOND_FIRMWARE, 4) != 0x31313738)
        return; /* this board has none */
    sender_stop(&sender);
    BKUP_Write(BKUP_REG5, SWITCH_MAGIC);
    WDG_InitTypeDef watchdog;
    u32 count, divider;
    WDG_Scalar(5, &count, &divider);
    watchdog.CountProcess = count;
    watchdog.DivFacProcess = divider;
    WDG_Init(&watchdog);
    WDG_Cmd(ENABLE);
    for(;;) {
    }
}

/* Text between messages; the gift app never sends any. */
static void hear_hello(Port* port, uint8_t byte) {
    static const char hello[] = "HELLO\n";
    if(byte != hello[port->hello]) port->hello = 0;
    if(byte == hello[port->hello] && !hello[++port->hello]) {
        port->hello = 0;
        start_second_firmware();
    }
}

void setup() {
    pinMode(LED_R, OUTPUT);
    pinMode(LED_G, OUTPUT);
    pinMode(LED_B, OUTPUT);
    digitalWrite(LED_R, LOW);
    digitalWrite(LED_G, LOW);
    digitalWrite(LED_B, LOW);

    LwIP_Init();
    const bool radio = wifi_on(RTW_MODE_STA) >= 0;
    wifi_set_autoreconnect(0);

    sender.board = LINK_BOARD_BW16;
    sender.reply = reply;
    sender.radio_start = radio_start;
    sender.radio_stop = radio_stop;
    open_port(&ports[0], PB_1, PB_2);
    open_port(&ports[1], PA_7, PA_8);
    digitalWrite(radio ? LED_B : LED_R, HIGH); /* blue: ready */
}

void loop() {
    static int64_t heard;
    for(Port& port : ports) {
        while(port.tail != port.head) {
            const uint8_t byte = port.ring[port.tail];
            port.tail = (port.tail + 1) % RING_SIZE;
            if(!port.parser.state) hear_hello(&port, byte);
            if(link_feed(&port.parser, byte)) {
                heard = now_us();
                answer_to = &port;
                sender_handle(&sender, &port.parser, heard);
            }
        }
    }
    const int64_t now = now_us();
    if(sender.running && now - heard > SILENCE_US) sender_stop(&sender);
    beacon_tick(now);
    delay(1);
}
