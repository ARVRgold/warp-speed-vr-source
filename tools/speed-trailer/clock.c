/* A clock for filming: while the camera rolls, the thread that asks (Unity's main thread) sees time move by exactly one film frame per
   frame, however long the frame took to draw. Parts of the game step on real time (races, bullets, vehicles), which Unity's
   captureDeltaTime does not touch. Loaded with LD_PRELOAD by render.sh; does nothing until V030Trailer calls trailer_clock. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <sys/time.h>
#include <time.h>

typedef int (*clock_fn)(clockid_t, struct timespec *);
static clock_fn real_clock;
static volatile int used, rolling;
static pthread_t owner;
static long long now_ns, offset_ns, ticks, tick_real, last_ns;
#define PATIENCE 250000000LL

static long long real_ns(clockid_t id) {
  struct timespec t;
  if (!real_clock) real_clock = (clock_fn)dlsym(RTLD_NEXT, "clock_gettime");
  real_clock(id, &t);
  return t.tv_sec * 1000000000LL + t.tv_nsec;
}

int clock_gettime(clockid_t id, struct timespec *t) {
  if (!real_clock) real_clock = (clock_fn)dlsym(RTLD_NEXT, "clock_gettime");
  if (!used || (id != CLOCK_MONOTONIC && id != CLOCK_MONOTONIC_RAW) || !pthread_equal(pthread_self(), owner)) return real_clock(id, t);
  long long ns;
  if (rolling) {
    /* a little progress on every question, and real time again when a frame has waited for a quarter of a second: a loop that waits ends */
    long long waited = real_ns(CLOCK_MONOTONIC) - tick_real;
    ns = now_ns + 20 * ticks++ + (waited > PATIENCE ? waited - PATIENCE : 0);
    last_ns = ns;
  } else ns = real_ns(CLOCK_MONOTONIC) - offset_ns;
  t->tv_sec = ns / 1000000000LL; t->tv_nsec = ns % 1000000000LL;
  return 0;
}

/* on: one more frame of `seconds` begins. off: time runs by itself again, from where it stands. */
__attribute__((visibility("default"))) int trailer_clock(int on, double seconds) {
  if (on) {
    if (!rolling) { now_ns = real_ns(CLOCK_MONOTONIC) - offset_ns; owner = pthread_self(); used = 1; rolling = 1; }
    now_ns += (long long)(seconds * 1e9 + .5); ticks = 0; tick_real = real_ns(CLOCK_MONOTONIC);
    if (now_ns <= last_ns) now_ns = last_ns + 1000000;
  } else if (rolling) { offset_ns = real_ns(CLOCK_MONOTONIC) - now_ns; rolling = 0; }
  return 1;
}
