#pragma once
// Pengganti colour_filter.h untuk uji.
inline constexpr int COLOUR_HUE_MAX = 180, COLOUR_MAX = 100;
struct ColourAdjust {
    int hue = 0, temperature = 0, tint = 0, brightness = 0, contrast = 0, saturation = 0, gamma = 0;
};
