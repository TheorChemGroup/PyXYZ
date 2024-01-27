#pragma once

#ifdef CHEMCPPUTILS_ENABLE_CHECKPOINTS
    #define checkpoint(message) \
        do { \
            fmt::print("Reached checkpoint: \"{}\". File {}:{}", message, __FILE__, __LINE__); std::cout << std::endl; \
        } while (0)
#else
    // Cut out in release version
    #define checkpoint(message)
#endif
