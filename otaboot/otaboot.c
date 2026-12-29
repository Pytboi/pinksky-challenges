/* otaboot: checks a firmware update and writes it to (simulated) flash.
 *
 * Image, little endian:
 *   header   magic u32 | version u32 | payload_len u32 | table u32 | segments u32 | mac[32]
 *   payload  the data, then a table: segments * { flash_offset u32 | data_offset u32 | length u32 }
 * table and data_offset count from the start of the payload.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAGIC 0x31415446u /* "FTA1" */
#define FLASH_SIZE 65536u
#define HEADER_SIZE 52u
#define SEGMENT_SIZE 12u

struct device {
    uint8_t flash[FLASH_SIZE];
    uint32_t version;
};

/* ---- SHA-256 and HMAC ---- */

static const uint32_t K[64] = {
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};

static uint32_t rotr(uint32_t x, int n) { return x >> n | x << (32 - n); }

static void sha_block(uint32_t h[8], const uint8_t *p) {
    uint32_t w[64], v[8];
    for (int i = 0; i < 16; i++)
        w[i] = (uint32_t)p[4*i] << 24 | (uint32_t)p[4*i+1] << 16 | (uint32_t)p[4*i+2] << 8 | p[4*i+3];
    for (int i = 16; i < 64; i++)
        w[i] = w[i-16] + w[i-7] + (rotr(w[i-15],7) ^ rotr(w[i-15],18) ^ w[i-15] >> 3)
             + (rotr(w[i-2],17) ^ rotr(w[i-2],19) ^ w[i-2] >> 10);
    memcpy(v, h, sizeof v);
    for (int i = 0; i < 64; i++) {
        uint32_t a = v[7] + (rotr(v[4],6) ^ rotr(v[4],11) ^ rotr(v[4],25))
                   + ((v[4] & v[5]) ^ (~v[4] & v[6])) + K[i] + w[i];
        uint32_t b = (rotr(v[0],2) ^ rotr(v[0],13) ^ rotr(v[0],22))
                   + ((v[0] & v[1]) ^ (v[0] & v[2]) ^ (v[1] & v[2]));
        memmove(v + 1, v, 7 * sizeof *v);
        v[4] += a;
        v[0] = a + b;
    }
    for (int i = 0; i < 8; i++) h[i] += v[i];
}

/* SHA-256 of a 64 byte block followed by msg. */
static void sha_after_block(const uint8_t block[64], const uint8_t *msg, size_t len, uint8_t out[32]) {
    uint32_t h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
    uint8_t tail[128] = {0};
    uint64_t bits = (64 + (uint64_t)len) * 8;
    size_t rest = len % 64, end = rest < 56 ? 64 : 128;
    sha_block(h, block);
    for (size_t i = 0; i + 64 <= len; i += 64) sha_block(h, msg + i);
    if (rest) memcpy(tail, msg + len - rest, rest);
    tail[rest] = 0x80;
    for (int i = 0; i < 8; i++) tail[end - 1 - i] = (uint8_t)(bits >> 8 * i);
    sha_block(h, tail);
    if (end == 128) sha_block(h, tail + 64);
    for (int i = 0; i < 32; i++) out[i] = (uint8_t)(h[i / 4] >> (24 - 8 * (i % 4)));
}

static void hmac_sha256(const uint8_t key[32], const uint8_t *msg, size_t len, uint8_t out[32]) {
    uint8_t inner[64], outer[64], mid[32];
    memset(inner, 0x36, 64);
    memset(outer, 0x5c, 64);
    for (int i = 0; i < 32; i++) { inner[i] ^= key[i]; outer[i] ^= key[i]; }
    sha_after_block(inner, msg, len, mid);
    sha_after_block(outer, mid, 32, out);
}

/* ---- update ---- */

static uint32_t u32(const uint8_t *p) {
    return p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static const char *apply(struct device *dev, const uint8_t *image, uint32_t size, const uint8_t key[32]) {
    uint8_t mac[32];
    if (size < HEADER_SIZE || u32(image) != MAGIC) return "not a firmware image";

    uint32_t version = u32(image + 4);
    uint32_t payload_len = u32(image + 8);
    uint32_t table = u32(image + 12), segments = u32(image + 16);
    const uint8_t *payload = image + HEADER_SIZE;

    if (version <= dev->version) return "older than the installed version";
    if (payload_len > size - HEADER_SIZE) return "truncated image";
    if (table + segments * SEGMENT_SIZE > size - HEADER_SIZE) return "truncated segment table";

    hmac_sha256(key, payload, payload_len, mac);
    if (memcmp(mac, image + 20, sizeof mac) != 0) return "bad signature";

    for (uint32_t i = 0; i < segments; i++) {
        const uint8_t *seg = payload + table + i * SEGMENT_SIZE;
        uint32_t to = u32(seg), from = u32(seg + 4), len = u32(seg + 8);
        if (to + len > FLASH_SIZE) return "segment outside flash";
        if (from + len > size - HEADER_SIZE) return "segment outside image";
        memcpy(dev->flash + to, payload + from, len);
    }
    dev->version = version;
    return NULL;
}

static uint8_t *slurp(const char *path, size_t *size) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(2); }
    size_t cap = 1 << 20;
    uint8_t *buf = malloc(cap);
    if (!buf) exit(2);
    *size = fread(buf, 1, cap, f);
    fclose(f);
    return realloc(buf, *size ? *size : 1);
}

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: otaboot KEY INSTALLED_VERSION IMAGE\n");
        return 2;
    }
    size_t key_size, size;
    uint8_t *key = slurp(argv[1], &key_size), *image = slurp(argv[3], &size);
    if (key_size != 32) { fprintf(stderr, "the key must be 32 bytes\n"); return 2; }

    struct device *dev = calloc(1, sizeof *dev);
    if (!dev) return 2;
    dev->version = (uint32_t)strtoul(argv[2], NULL, 10);

    const char *err = apply(dev, image, (uint32_t)size, key);
    if (err) printf("rejected: %s\n", err);
    else printf("installed version %u\n", dev->version);
    printf("flash starts with: \"%.32s\"\n", (char *)dev->flash);
    free(dev); free(image); free(key);
    return err != NULL;
}
