#pragma once

#define _USE_MATH_DEFINES
#include <math.h>

namespace ChemCppUtils {
    constexpr double H2KC = 627.509474063; // Hartree to kcal/mol
    constexpr double KC2H = 1 / H2KC;
    constexpr double DEG2RAD = 0.0174532925199432957692; // Degrees to radians
    constexpr double RAD2DEG = 1 / DEG2RAD;
}
