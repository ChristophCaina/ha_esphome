# Upstream-Issue für espressif/esp-usb (Entwurf)

Einreichen unter: https://github.com/espressif/esp-usb/issues/new
Patch: Fork https://github.com/ChristophCaina/esp-usb/tree/fix/jabra-uac (gegen esp-usb master d78bade)

---

**Title:** usb_host_uac: AS interface parsing stops at CS endpoint descriptor before the standard endpoint descriptor → ep_mps = 0, "Calculated packet size exceeds endpoint max packet size"

### Environment
- Component: `espressif/usb_host_uac` 1.5.0 (same code on master)
- ESP-IDF 5.5.6, ESP32-S3 (ESP32-S3-BOX-3 dock USB-A, full speed), used via ESPHome `usb_audio`
- Device: Jabra Link USB dongle (Evolve 65 headset), VID `0x0B0E` PID `0x24C8`,
  behind its own internal hub (VID `0x0A12` PID `0x4010`, needs `CONFIG_USB_HOST_HUBS_SUPPORTED`)

### Descriptor (speaker streaming interface)
```
Interface 1 alt 0: class 1/2, 0 endpoints
Interface 1 alt 1: class 1/2, 1 endpoint
  CS_INTERFACE AS_GENERAL (7 bytes)
  CS_INTERFACE FORMAT_TYPE I: 2 ch, subframe 2, 16 bit, 5 discrete rates: 8000 16000 32000 44100 48000
  CS_ENDPOINT  EP_GENERAL (7 bytes)                 <-- comes BEFORE the standard endpoint
  ENDPOINT 0x03 OUT, isochronous, wMaxPacketSize 192, bInterval 1
Interface 2 alt 1: microphone, 1 ch, 16 bit, 16000 Hz, EP 0x83 IN, wMaxPacketSize 32
```

### Problem 1 – endpoint never parsed
`uac_host_interface_add()` sets `parse_continue = false` as soon as it sees the
`UAC_CS_ENDPOINT / EP_GENERAL` descriptor, assuming the standard endpoint descriptor was
already parsed. On this device the order is reversed, so `ep_addr`, `ep_mps`, `ep_attr`
and `interval` stay 0 for the alternate setting. Every `uac_host_device_start()` then fails:

```
E uac-host: uac_host_device_start(2407): Calculated packet size exceeds endpoint max packet size
W usb_audio: Failed to start Speaker stream: ESP_ERR_INVALID_SIZE
```
(for every rate: 48000 → 192 B, 44100 → 180 B, 32000 → 128 B, while the device declares 192 B)

Related: without a CS endpoint descriptor the loop also doesn't stop at the next
interface descriptor, so a following interface's endpoint could overwrite the values.

### Problem 2 – `bSamFreqType > UAC_FREQ_NUM_MAX`
With 5 rates and the default `CONFIG_UAC_FREQ_NUM_MAX=4` only 4 rates are stored (48000 is
lost, warning "Frequency Number 5 exceed the maximum 4"), but `dev_alt_param.sample_freq_type`
is still set to 5. The rate lookup in `uac_host_device_start()` iterates
`j < sample_freq_type` over `sample_freq[UAC_FREQ_NUM_MAX]` → out-of-bounds read.

### Proposed fix (tested, playback works at 48 kHz)
- On `EP_GENERAL`: only stop parsing if the endpoint descriptor has already been seen.
- On a standard endpoint descriptor: keep the first one of the alt setting.
- Stop parsing at the next `INTERFACE` / `INTERFACE_ASSOCIATION` descriptor.
- Clamp `sample_freq_type` to `UAC_FREQ_NUM_MAX`.

Patch attached / PR follows. Workaround for users today: `CONFIG_UAC_FREQ_NUM_MAX=8` fixes the
missing 48 kHz, but Problem 1 still needs the code change.
