#!/usr/bin/env python3
"""Erzeugt den Thread-Datensatz als TLV-Hexstring aus der Border-Router-Config.

Hintergrund: ESPHome auf dem nRF52840 (Teelichter) akzeptiert den Datensatz nur
als `tlv:`. Der Border Router (ESP32-C6) nutzt die Einzelfelder. Damit beide
sicher im selben Netz landen, wird der TLV aus genau diesem openthread-Block
gebaut; `!secret`-Werte werden aus secrets.yaml aufgelöst.

Aufruf (aus dem Repo-Stamm):
    python3 tools/thread/thread_tlv.py esphome/thread-border-router.yaml /config/esphome/secrets.yaml
Ausgabe:
    thread_tlv: "0e08..."   -> so in secrets.yaml übernehmen
"""
import ipaddress
import sys

import yaml


class Secret(str):
    pass


class Loader(yaml.SafeLoader):
    pass


def _secret(loader, node):
    return Secret(loader.construct_scalar(node))


def _ignore(loader, suffix, node):
    return None   # !include, !remove, !extend … sind hier egal


Loader.add_constructor("!secret", _secret)
Loader.add_multi_constructor("!", _ignore)


def resolve(value, secrets):
    if isinstance(value, Secret):
        if str(value) not in secrets:
            sys.exit(f"Secret '{value}' fehlt in secrets.yaml")
        return secrets[str(value)]
    return value


def hexbytes(value, length, name):
    if isinstance(value, int):
        return value.to_bytes(length, "big")
    s = str(value).strip().lower()
    if s.startswith("0x"):
        s = s[2:]
    s = s.replace(":", "").replace(" ", "")
    b = bytes.fromhex(s)
    if len(b) != length:
        sys.exit(f"{name}: {len(b)} Bytes statt {length}")
    return b


def to_int(value):
    return value if isinstance(value, int) else int(str(value).strip(), 0)


def tlv(t, payload):
    return bytes([t, len(payload)]) + payload


def build(ot):
    prefix = ipaddress.IPv6Network(str(ot["mesh_local_prefix"]), strict=False)
    out = b""
    out += tlv(0x0E, (1).to_bytes(6, "big") + (0).to_bytes(2, "big"))     # Active Timestamp
    out += tlv(0x00, bytes([0]) + to_int(ot["channel"]).to_bytes(2, "big"))  # Channel (Page 0)
    out += tlv(0x35, bytes.fromhex("0004001fffe0"))                        # Channel Mask 11–26
    out += tlv(0x02, hexbytes(ot["ext_pan_id"], 8, "ext_pan_id"))
    out += tlv(0x07, prefix.network_address.packed[:8])                    # Mesh-Local Prefix
    out += tlv(0x05, hexbytes(ot["network_key"], 16, "network_key"))
    out += tlv(0x03, str(ot["network_name"]).encode())                     # Network Name
    out += tlv(0x01, to_int(ot["pan_id"]).to_bytes(2, "big"))             # PAN ID
    out += tlv(0x04, hexbytes(ot["pskc"], 16, "pskc"))
    out += tlv(0x0C, bytes.fromhex("02a0f7f8"))                            # Security Policy
    return out.hex()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        ot = yaml.load(f, Loader=Loader)["openthread"]
    with open(sys.argv[2], encoding="utf-8") as f:
        secrets = yaml.safe_load(f) or {}
    keys = ["channel", "network_name", "network_key", "pan_id",
            "ext_pan_id", "pskc", "mesh_local_prefix"]
    missing = [k for k in keys if k not in ot]
    if missing:
        sys.exit(f"Im openthread-Block fehlen: {', '.join(missing)}")
    ot = {k: resolve(ot[k], secrets) for k in keys}
    print(f'thread_tlv: "{build(ot)}"')
