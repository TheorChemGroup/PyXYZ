#pragma once

#include <vector>


namespace ChemCppUtils {

template <class T>
bool vectors_are_equal(const std::vector<T>& a, const std::vector<T>& b) {
    if (a.size() != b.size())
        return false;
    return std::equal(a.cbegin(), a.cend(), b.cbegin());
}

// Adds 1 (if types allow) to each element of the origina vector
template<typename T>
std::vector<T> index_from_one(const std::vector<T>& vec) {
    std::vector<T> result;
    result.reserve(vec.size());
    for (const auto& elem : vec) {
        result.push_back(elem + 1);
    }
    return result;
}

// TODO: Document what these two functions are doing...
template <typename T, typename Arg> // Yep, it's definitely me who wrote it
auto at(T&& obj, Arg&& arg) {
    if constexpr (std::is_pointer_v<std::decay_t<T>>) {
        return (*obj).at(std::forward<Arg>(arg));
    } else {
        return obj.at(std::forward<Arg>(arg));
    }
}

template <typename T>
auto& ref(T&& arg) {
    if constexpr (std::is_pointer_v<std::remove_reference_t<T>>) {
        return *arg;
    } else {
        return arg;
    }
}


} // namespace ChemCppUtils
