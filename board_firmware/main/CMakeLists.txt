idf_component_register(
    SRCS "main.c" "gift_sender.c" "../../flipper_app/link_proto.c"
    INCLUDE_DIRS "." "../../flipper_app"
    REQUIRES esp_wifi esp_event esp_netif esp_timer nvs_flash driver)
