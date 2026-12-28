/* Flipper Wi-Fi Developer Board (ESP32-S2) firmware for the PokeUDS Gift app: takes ready-made beacons over
 * UART0 (the Flipper's pins 13/14) and repeats them on one channel. It receives nothing and joins nothing. */
#include "driver/gpio.h"
#include "driver/uart.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "esp_timer.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "gift_sender.h"
#include "nvs_flash.h"

#define PIN_TX    43
#define PIN_RX    44
#define LED_BLUE  4 /* the board's RGB LED is lit by a low level */
#define LED_GREEN 5
#define LED_RED   6
#define SILENCE_US 6000000 /* stop when the Flipper app is gone (it pings every second) */

static Sender s_sender;
static LinkParser s_parser;
static esp_timer_handle_t s_timer;
static SemaphoreHandle_t s_lock; /* held while a beacon is prepared and handed to the driver */

static void beacon_tick(void* unused) {
    (void)unused;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    size_t length;
    const uint8_t* mpdu = sender_next(&s_sender, esp_timer_get_time(), &length);
    if(mpdu) {
        if(esp_wifi_80211_tx(WIFI_IF_STA, mpdu, (int)length, false) == ESP_OK)
            s_sender.sent++;
        else
            s_sender.failed++;
    }
    xSemaphoreGive(s_lock);
}

static void radio_stop(void) {
    esp_timer_stop(s_timer);
    xSemaphoreTake(s_lock, portMAX_DELAY); /* a tick already running finishes first */
    s_sender.running = false;
    xSemaphoreGive(s_lock);
    esp_wifi_stop();
    gpio_set_level(LED_GREEN, 1);
}

static bool radio_start(uint8_t channel, const uint8_t mac[6], uint32_t interval_us) {
    gpio_set_level(LED_RED, 1);
    if(esp_wifi_set_mac(WIFI_IF_STA, mac) == ESP_OK && esp_wifi_start() == ESP_OK &&
       esp_wifi_set_ps(WIFI_PS_NONE) == ESP_OK &&
       esp_wifi_set_channel(channel, WIFI_SECOND_CHAN_NONE) == ESP_OK &&
       esp_timer_start_periodic(s_timer, interval_us) == ESP_OK) {
        gpio_set_level(LED_GREEN, 0);
        return true;
    }
    esp_wifi_stop();
    gpio_set_level(LED_RED, 0);
    return false;
}

static void reply(const uint8_t* data, size_t length) {
    uart_write_bytes(UART_NUM_0, data, length);
}

void app_main(void) {
    const gpio_config_t leds = {
        .pin_bit_mask = (1ULL << LED_BLUE) | (1ULL << LED_GREEN) | (1ULL << LED_RED),
        .mode = GPIO_MODE_OUTPUT,
    };
    gpio_config(&leds);
    gpio_set_level(LED_BLUE, 1);
    gpio_set_level(LED_GREEN, 1);
    gpio_set_level(LED_RED, 1);

    if(nvs_flash_init() != ESP_OK) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ESP_ERROR_CHECK(nvs_flash_init());
    }
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    wifi_init_config_t wifi = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&wifi));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
    ESP_ERROR_CHECK(esp_wifi_set_protocol(WIFI_IF_STA, WIFI_PROTOCOL_11B | WIFI_PROTOCOL_11G));

    s_lock = xSemaphoreCreateMutex();
    const esp_timer_create_args_t timer = {.callback = beacon_tick, .name = "beacon"};
    ESP_ERROR_CHECK(esp_timer_create(&timer, &s_timer));

    const uart_config_t uart = {
        .baud_rate = LINK_BAUD,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_0, 4096, 0, 0, NULL, 0));
    ESP_ERROR_CHECK(uart_param_config(UART_NUM_0, &uart));
    ESP_ERROR_CHECK(uart_set_pin(UART_NUM_0, PIN_TX, PIN_RX, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));

    s_sender.reply = reply;
    s_sender.radio_start = radio_start;
    s_sender.radio_stop = radio_stop;
    gpio_set_level(LED_BLUE, 0); /* ready */

    int64_t heard = esp_timer_get_time();
    for(;;) {
        uint8_t bytes[128];
        const int got = uart_read_bytes(UART_NUM_0, bytes, sizeof(bytes), pdMS_TO_TICKS(20));
        for(int i = 0; i < got; i++) {
            if(link_feed(&s_parser, bytes[i])) {
                heard = esp_timer_get_time();
                sender_handle(&s_sender, &s_parser, heard);
            }
        }
        if(s_sender.running && esp_timer_get_time() - heard > SILENCE_US) sender_stop(&s_sender);
    }
}
