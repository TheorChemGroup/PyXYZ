#pragma once

#if defined(CHEMCPPUTILS_ASSERTIONS_FILELINE)
    #define assertm(expr, message) \
        do { \
            if (!(expr)) { \
                throw std::runtime_error(fmt::format("Error: \"{}\" Assertion failed at {}:{}", message, __FILE__, __LINE__)); \
            } \
        } while (0)
#elif defined(CHEMCPPUTILS_DISABLE_ASSERTIONS)
    #define assertm(expr, message)
#else
    #define assertm(expr, message) \
        do { \
            if (!(expr)) { \
                throw std::runtime_error(message); \
            } \
        } while (0)
#endif
