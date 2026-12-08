/*
 * minimp3 by lieff (https://github.com/lieff/minimp3), public domain (CC0, see the notice in minimp3.h).
 * Built as C++ (/TP) like BTstack: the Xbox 360 C compiler is C89. Plain C path (no SSE/NEON on Xenon), MP3 only.
 */
#define MINIMP3_IMPLEMENTATION
#define MINIMP3_ONLY_MP3
#define MINIMP3_NO_SIMD
#include "minimp3.h"
