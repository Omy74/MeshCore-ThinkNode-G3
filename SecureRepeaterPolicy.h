#pragma once
#include <Packet.h>

namespace secure_repeater {

// MeshCore-Secure 1.19.0c group wire format: hash, flags, nonce,
// ciphertext (optionally padded), authentication tag. Relays have no PSK:
// this checks framing, NOT authenticity.
inline bool hasSecureGroupFraming(const mesh::Packet& p) {
  const size_t total = p.payload_len;
  if (p.getPayloadVer() != PAYLOAD_VER_1 ||
      total <= 30 || total > 184 || (total - 3) % 16 == 0) return false;
  const uint8_t flags = p.payload[1];
  if (flags != 0x01 && flags != 0x81) return false;
  const bool pad = flags == 0x81;
  const size_t n = total - 30 - pad;
  return n > 0 && pad == ((n + 27) % 16 == 0);
}

inline bool allowTransit(const mesh::Packet& p, bool secure) {
  if (!secure) return true;
  switch (p.getPayloadType()) {
    case PAYLOAD_TYPE_GRP_TXT:
    case PAYLOAD_TYPE_GRP_DATA:
      return hasSecureGroupFraming(p);
    // Keep discovery, path management, diagnostics and the complete direct
    // administration exchange. Encrypted ordinary DMs share these types.
    case PAYLOAD_TYPE_ADVERT:
    case PAYLOAD_TYPE_ANON_REQ:
    case PAYLOAD_TYPE_REQ:
    case PAYLOAD_TYPE_RESPONSE:
    case PAYLOAD_TYPE_TXT_MSG:
    case PAYLOAD_TYPE_ACK:
    case PAYLOAD_TYPE_PATH:
    case PAYLOAD_TYPE_TRACE:
    case PAYLOAD_TYPE_CONTROL:
      return true;
    default:
      return false;
  }
}
}
