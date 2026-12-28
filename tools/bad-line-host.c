// For tests over a worse line (tools/bad-line.py): the game's host listens on 127.0.0.1 only instead of on every address, so the go-between can have the same port on 127.0.0.2.
// tools/encore-mp.sh builds and preloads it into the test's host when ENCORE_MP_LINE is set. Never part of the game.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <netinet/in.h>
#include <sys/socket.h>
int bind(int s, const struct sockaddr *a, socklen_t n)
{
    static int (*real)(int, const struct sockaddr *, socklen_t); if (!real) *(void **)&real = dlsym(RTLD_NEXT, "bind");
    if (a && a->sa_family == AF_INET && n >= sizeof(struct sockaddr_in)) { struct sockaddr_in b = *(const struct sockaddr_in *)a; if (b.sin_port == htons(24760) && b.sin_addr.s_addr == htonl(INADDR_ANY)) { b.sin_addr.s_addr = htonl(INADDR_LOOPBACK); return real(s, (struct sockaddr *)&b, sizeof b); } }
    return real(s, a, n);
}
