#pragma once

#include <limits>
#include <boost/lexical_cast.hpp>
#include <boost/filesystem.hpp>
#include <boost/algorithm/string.hpp>

#include <chemcpputils/basic_includes.h>

#include <fmt/core.h>
#include <fmt/args.h>

#include <Eigen/Dense>
#include <nlohmann/json.hpp>

#ifdef WIN_PLATFORM
    #include <windows.h>
    #include <stdio.h>
    #include <wchar.h>
    #include <string.h>
#endif
