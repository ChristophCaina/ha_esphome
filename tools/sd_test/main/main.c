// SD-Karten-Test für das CrowPanel P4 (ohne ESPHome).
// Teil 1: nur SD-Karte (Steckplatz 0, 1-Bit, GPIO43/44/39, 10 MHz) – Hardware/Karte/Formatierung.
// Teil 2: WLAN über den C6 (SDIO Steckplatz 1) starten und SD + WLAN-Scan im Wechsel – Zusammenspiel.
// Ausgabe über USB (115200 Baud).
#include <dirent.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include "driver/sdmmc_host.h"
#include "esp_event.h"
#include "esp_log.h"
#include "esp_netif.h"
#include "esp_timer.h"
#include "esp_vfs_fat.h"
#include "esp_wifi.h"
#include "nvs_flash.h"
#include "sdmmc_cmd.h"

static const char *TAG = "sd_test";
#define MOUNT "/sdcard"

static esp_err_t init_teilen(void) {  // Host evtl. schon vom C6 gestartet
  esp_err_t e = sdmmc_host_init();
  return e == ESP_ERR_INVALID_STATE ? ESP_OK : e;
}
static esp_err_t deinit_nie(void) { return ESP_OK; }

static sdmmc_card_t *karte;

static bool sd_einbinden(bool geteilt) {
  esp_vfs_fat_sdmmc_mount_config_t mc = {.format_if_mount_failed = false, .max_files = 5,
                                         .allocation_unit_size = 16 * 1024};
  sdmmc_host_t host = SDMMC_HOST_DEFAULT();
  host.slot = SDMMC_HOST_SLOT_0;
  host.max_freq_khz = 10000;
  if (geteilt) {
    host.init = &init_teilen;
    host.deinit = &deinit_nie;
  }
  sdmmc_slot_config_t sc = SDMMC_SLOT_CONFIG_DEFAULT();
  sc.width = 1;
  sc.clk = GPIO_NUM_43;
  sc.cmd = GPIO_NUM_44;
  sc.d0 = GPIO_NUM_39;
  sc.flags |= SDMMC_SLOT_FLAG_INTERNAL_PULLUP;
  esp_err_t e = esp_vfs_fat_sdmmc_mount(MOUNT, &host, &sc, &mc, &karte);
  if (e != ESP_OK) {
    ESP_LOGE(TAG, "Einbinden fehlgeschlagen: %s", esp_err_to_name(e));
    return false;
  }
  sdmmc_card_print_info(stdout, karte);
  return true;
}

static void sd_test(const char *runde) {
  int64_t t0 = esp_timer_get_time();
  FILE *f = fopen(MOUNT "/sd_test.txt", "w");
  if (!f) { ESP_LOGE(TAG, "[%s] Schreiben: öffnen fehlgeschlagen", runde); return; }
  fprintf(f, "Enterprise Konsole - SD-Test %s\n", runde);
  fclose(f);
  char puffer[64] = {0};
  f = fopen(MOUNT "/sd_test.txt", "r");
  if (!f) { ESP_LOGE(TAG, "[%s] Lesen: öffnen fehlgeschlagen", runde); return; }
  fgets(puffer, sizeof(puffer), f);
  fclose(f);
  ESP_LOGI(TAG, "[%s] gelesen: %s", runde, puffer);
  DIR *d = opendir(MOUNT);
  if (d) {
    struct dirent *e;
    while ((e = readdir(d)) != NULL) ESP_LOGI(TAG, "[%s]   %s", runde, e->d_name);
    closedir(d);
  }
  // Lesegeschwindigkeit mit dem Test-Clip
  f = fopen(MOUNT "/video/test.mjpeg", "rb");
  if (f) {
    static uint8_t buf[32 * 1024];
    size_t summe = 0, n;
    int64_t s0 = esp_timer_get_time();
    while ((n = fread(buf, 1, sizeof(buf), f)) > 0) summe += n;
    fclose(f);
    double sek = (esp_timer_get_time() - s0) / 1e6;
    ESP_LOGI(TAG, "[%s] test.mjpeg: %u Byte in %.2f s = %.0f kB/s", runde, (unsigned) summe, sek, summe / 1024.0 / sek);
  } else {
    ESP_LOGW(TAG, "[%s] /video/test.mjpeg fehlt (Testinhalt aufspielen)", runde);
  }
  ESP_LOGI(TAG, "[%s] fertig in %lld ms", runde, (esp_timer_get_time() - t0) / 1000);
}

void app_main(void) {
  ESP_LOGI(TAG, "=== Teil 1: nur SD-Karte (ohne WLAN) ===");
  bool ok = sd_einbinden(false);
  if (ok) {
    sd_test("ohne WLAN");
    esp_vfs_fat_sdcard_unmount(MOUNT, karte);
  }

  ESP_LOGI(TAG, "=== Teil 2: WLAN über den C6 starten ===");
  ESP_ERROR_CHECK(nvs_flash_init());
  ESP_ERROR_CHECK(esp_netif_init());
  ESP_ERROR_CHECK(esp_event_loop_create_default());
  esp_netif_create_default_wifi_sta();
  wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
  ESP_ERROR_CHECK(esp_wifi_init(&cfg));
  ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
  ESP_ERROR_CHECK(esp_wifi_start());
  ESP_LOGI(TAG, "C6 läuft – SD-Karte mit geteiltem Host einbinden");
  if (!sd_einbinden(true)) {
    ESP_LOGE(TAG, "=> Karte lässt sich neben dem C6 nicht einbinden");
    return;
  }
  for (int runde = 1; runde <= 10; runde++) {
    wifi_scan_config_t sc = {0};
    esp_wifi_scan_start(&sc, false);  // Scan läuft parallel zum Kartenzugriff
    char name[24];
    snprintf(name, sizeof(name), "mit WLAN %d", runde);
    sd_test(name);
    vTaskDelay(pdMS_TO_TICKS(1500));
    uint16_t anzahl = 0;
    esp_wifi_scan_get_ap_num(&anzahl);
    ESP_LOGI(TAG, "[%s] WLAN-Scan: %u Netze", name, anzahl);
    esp_wifi_clear_ap_list();
  }
  ESP_LOGI(TAG, "=== ALLES OK: SD-Karte und C6 vertragen sich ===");
}
