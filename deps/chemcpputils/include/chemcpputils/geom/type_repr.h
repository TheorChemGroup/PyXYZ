#pragma once

#include <chemcpputils/geom/linear_algebra.h>
#include <chemcpputils/pybind11_load.h>


namespace ChemCppUtils {

template <class T>
inline auto convert_to_py(const T& obj) {
    if constexpr(std::is_base_of_v<py::object, T>)
        return obj;
    else
        return py::cast(obj);
}

template <class VType>
py::list vector_to_pylist(const VType& v) {
    py::list res;
    for (unsigned int i = 0; i < v.size(); ++i)
        res.append(v[i]);
    return res;
}

template <class MType>
py::list umatrix_to_pylist(const MType& m) {
    py::list res;
    for (unsigned int i = 0; i < m.size1 (); ++ i) {
        py::list temp;
        for (unsigned int j = 0; j < m.size2 (); ++ j)
            temp.append(py::cast(m(i, j)));
        res.append(temp);
    }
    return res;
}

template <class VType>
std::string repr_vector(const VType& v) {
    return py::repr(py::handle(vector_to_pylist(v))).cast<std::string>();
}

template <class MType>
std::string repr_umatrix(const MType& m) {
    return py::repr(py::handle(umatrix_to_pylist(m))).cast<std::string>();
}

template<typename T, typename = void>
struct has_value_type : std::false_type {};
template<typename T>
struct has_value_type<T, std::void_t<typename T::value_type>> : std::true_type {};
template<typename T, typename = void>
struct has_array_type : std::false_type {};
template<typename T>
struct has_array_type<T, std::void_t<typename T::array_type>> : std::true_type {};

class BasicCoordinates; // defined at 'xyz_containers.h'

template <typename T>
const std::string repr(T obj) {
    if constexpr(has_value_type<T>::value && has_array_type<T>::value)
    {
        // Matrices
        if constexpr(std::is_base_of_v<umatrix4d_t, T>) {
            return repr_umatrix(obj);
        } else if constexpr(std::is_base_of_v<umatrix3d_t, T>) {
            return repr_umatrix(obj);
        } else if constexpr(std::is_base_of_v<umatrix_t, T>) {
            return repr_umatrix(obj);
        }
        // Vectors
        else if constexpr(std::is_base_of_v<uvector3d_t, T>) {
            return repr_vector(obj);
        } else if constexpr(std::is_base_of_v<uvector4d_t, T>) {
            return repr_vector(obj);
        } else if constexpr(std::is_base_of_v<uvector_t, T>) {
            return repr_vector(obj);
        }
    }
    // Coord containers
    else if constexpr(std::is_base_of_v<BasicCoordinates, T>) {
        return obj.repr();
    } else {
        return py::handle(py::repr(convert_to_py(obj))).cast<std::string>();
    }
}

} // namespace ChemCppUtils
