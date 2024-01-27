#pragma once

#include <boost/numeric/ublas/matrix.hpp>
#include <boost/numeric/ublas/matrix_proxy.hpp>
#include <boost/numeric/ublas/vector.hpp>
#include <boost/numeric/ublas/vector_proxy.hpp>
#include <boost/numeric/ublas/triangular.hpp>
#include <boost/numeric/ublas/lu.hpp>
#include <boost/numeric/ublas/io.hpp>
#include <gsl/gsl_cblas.h>

#include <chemcpputils/constants.h>

namespace ChemCppUtils {

// 'u' stands for ublas
using umatrix_t = boost::numeric::ublas::matrix<double>;
using umatrix4d_t = boost::numeric::ublas::fixed_matrix<double, 4, 4>;
using umatrix3d_t = boost::numeric::ublas::fixed_matrix<double, 3, 3>;

using uvector_t = boost::numeric::ublas::vector<double>;
using uvector3d_t = boost::numeric::ublas::fixed_vector<double, 3>;
using uvector4d_t = boost::numeric::ublas::fixed_vector<double, 4>;

inline double get_distance_raw(const double* a_xyz, const double* b_xyz) noexcept {
    double res[3];
    cblas_dcopy(3, a_xyz, 1, &res[0], 1);
    cblas_daxpy(3, -1.0, b_xyz, 1, &res[0], 1);
    return cblas_dnrm2(3, &res[0], 1);
}

inline double get_vangle_raw(const double* a_xyz, const double* b_xyz, const double* c_xyz) noexcept {
    double dirA[3];
    double dirC[3];
    cblas_dcopy(3, a_xyz, 1, &dirA[0], 1);
    cblas_dcopy(3, c_xyz, 1, &dirC[0], 1);
    cblas_daxpy(3, -1.0, b_xyz, 1, &dirA[0], 1);
    cblas_daxpy(3, -1.0, b_xyz, 1, &dirC[0], 1);
    
    double normA = cblas_dnrm2(3, &dirA[0], 1);
    double normC = cblas_dnrm2(3, &dirC[0], 1);
    cblas_dscal(3, 1 / normA, &dirA[0], 1);
    cblas_dscal(3, 1 / normC, &dirC[0], 1);
    return acos(cblas_ddot(3, &dirA[0], 1, &dirC[0], 1)) * RAD2DEG;
}

inline double get_dihedral_raw(const double* a_xyz, const double* b_xyz, const double* c_xyz, const double* d_xyz) noexcept {
    using namespace boost::numeric::ublas;

    uvector3d_t r_a, r_b, r_c, r_d;
    for (int i = 0; i < 3; ++i) {
        r_a(i) = a_xyz[i];
        r_b(i) = b_xyz[i];
        r_c(i) = c_xyz[i];
        r_d(i) = d_xyz[i];
    }

    uvector3d_t fr1_side = r_a - r_b;
    uvector3d_t fr1_mid = r_c - r_b;
    uvector3d_t fr2_mid = -fr1_mid;
    uvector3d_t fr2_side = r_d - r_c;
    fr1_side -= (inner_prod(fr1_side, fr1_mid) / inner_prod(fr1_mid, fr1_mid)) * fr1_mid;
    fr2_side -= (inner_prod(fr2_side, fr2_mid) / inner_prod(fr2_mid, fr2_mid)) * fr2_mid;
    fr1_side /= norm_2(fr1_side);
    fr2_side /= norm_2(fr2_side);

    auto dotprod = inner_prod(fr1_side, fr2_side);
    if (dotprod >= 1.0)
        dotprod = 0.99999999999;
    else if (dotprod <= -1.0)
        dotprod = -0.99999999999;
    auto ang = acos(dotprod);
    
    const double determinant = fr1_side(0) * (fr1_mid(1) * fr2_side(2) - fr1_mid(2) * fr2_side(1))
                             - fr1_mid(0) * (fr1_side(1) * fr2_side(2) - fr1_side(2) * fr2_side(1))
                             + fr2_side(0) * (fr1_side(1) * fr1_mid(2) - fr1_side(2) * fr1_mid(1));
    if (determinant < 0)
        ang = -ang;
    return ang;
}

inline double standardize_dihedral(double dih) {
    while (dih < -M_PI)
        dih += 2*M_PI;
    while (dih > M_PI)
        dih -= 2*M_PI;
    return dih;
}

inline void calc_cross(const double *v_A, const double *v_B, double *c_P) noexcept {
    c_P[0] = v_A[1] * v_B[2] - v_A[2] * v_B[1];
    c_P[1] = -(v_A[0] * v_B[2] - v_A[2] * v_B[0]);
    c_P[2] = v_A[0] * v_B[1] - v_A[1] * v_B[0];
}

template<class T>
void invert_matrix (const T& input, T& inverse) {
    using namespace boost::numeric::ublas;
    T A(input);
    permutation_matrix<std::size_t> pm(A.size1());
    lu_factorize(A, pm);
    inverse.assign(identity_matrix<typename T::value_type>(A.size1()));
    lu_substitute(A, pm, inverse);
}

} // namespace ChemCppUtils
