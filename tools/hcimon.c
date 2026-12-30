/* records all Bluetooth HCI traffic (kernel monitor channel) in btmon's btsnoop format. usage: hcimon FILE */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
struct addr { uint16_t family, dev, channel; };
static void be32(uint8_t *p, uint32_t v) { p[0]=v>>24; p[1]=v>>16; p[2]=v>>8; p[3]=v; }
int main(int c, char **v) {
    struct addr a = {31, 0xffff, 2};
    int s = socket(31, SOCK_RAW, 1);
    if (c < 2 || s < 0 || bind(s, (struct sockaddr *)&a, sizeof a)) { perror("hcimon"); return 1; }
    FILE *f = fopen(v[1], "w");
    if (!f) { perror(v[1]); return 1; }
    fwrite("btsnoop\0\0\0\0\1\0\0\x07\xd1", 16, 1, f);
    fflush(f);
    long total = 0;
    static uint8_t b[6 + 4096];
    while (total < 8 << 20) {
        int n = read(s, b, sizeof b);
        if (n < 0) return 1;
        if (n < 6) continue;
        uint16_t op = b[0] | b[1] << 8, idx = b[2] | b[3] << 8;
        struct timeval t; gettimeofday(&t, 0);
        uint64_t ts = 0x00dcddb30f2f8000ULL + (uint64_t)(t.tv_sec - 946684800) * 1000000 + t.tv_usec;
        uint8_t h[24];
        be32(h, n - 6); be32(h + 4, n - 6); be32(h + 8, (uint32_t)idx << 16 | op); be32(h + 12, 0);
        be32(h + 16, ts >> 32); be32(h + 20, ts);
        fwrite(h, 24, 1, f); fwrite(b + 6, n - 6, 1, f); fflush(f);
        total += n + 18;
    }
    return 0;
}
