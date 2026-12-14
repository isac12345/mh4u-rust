#pragma once
// Pengganti first_run.h untuk uji.
inline int adreno_fix_scale(int times, bool) { return times; }
inline int gpu_scale_limit() { return 0; }
inline bool first_run_fast_cores() { return true; }
