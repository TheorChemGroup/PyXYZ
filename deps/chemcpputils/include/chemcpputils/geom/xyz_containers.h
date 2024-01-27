#pragma once

#include <chemcpputils/geom/linear_algebra.h>
#include <chemcpputils/geom/type_repr.h>


namespace ChemCppUtils {

class BasicCoordinates {
    public:
        BasicCoordinates() { }
        
        virtual const std::string repr() const noexcept = 0;
        virtual inline const double* get_atom_raw(const int index) const noexcept = 0;

        inline double get_distance(const int a_idx, const int b_idx) const noexcept
        { return ChemCppUtils::get_distance_raw(this->get_atom_raw(a_idx),
                                            this->get_atom_raw(b_idx)); }

        inline double get_distance(const std::pair<int, int> idxs) const noexcept
        { return ChemCppUtils::get_distance_raw(this->get_atom_raw(idxs.first),
                                            this->get_atom_raw(idxs.second)); }
        
        inline double get_vangle(const int a_idx, const int b_idx, const int c_idx) const noexcept
        { return ChemCppUtils::get_vangle_raw(this->get_atom_raw(a_idx),
                                        this->get_atom_raw(b_idx),
                                        this->get_atom_raw(c_idx)); }
                    
        inline double get_dihedral(const int a_idx, const int b_idx, const int c_idx, const int d_idx) const noexcept
        { return ChemCppUtils::get_dihedral_raw(this->get_atom_raw(a_idx),
                                            this->get_atom_raw(b_idx),
                                            this->get_atom_raw(c_idx),
                                            this->get_atom_raw(d_idx)); }
};


template <class M>
class MapXyzContainer : public BasicCoordinates {
    protected:
        using parent_t = MapXyzContainer<M>;
        using core_container_t = parent_t;
        using base_t = M;
        base_t xyz_;

    public:
        using xyz_t = typename M::mapped_type;
        using iterator = typename base_t::iterator;
        using const_iterator = typename base_t::const_iterator;

        MapXyzContainer() { }

        template <class C> MapXyzContainer(const C& idx_container) {
            for (const auto& atom : idx_container)
                xyz_[atom] = xyz_t();
        }

        const std::string repr() const noexcept override {
            py::list atoms, res;
            for (const auto& [idx, _] : xyz_)
                atoms.append(idx);
            atoms.attr("sort")();

            for (const auto atom : atoms)
                res.append(vector_to_pylist(xyz_.at(py::handle(atom).cast<int>())));
            return py::repr(res).cast<std::string>();
        }

        inline xyz_t& operator[](const int& index) noexcept
        { return xyz_[index]; }
        inline xyz_t& at(const int& index) noexcept
        { return xyz_.at(index); }
        inline int count(const int& index) noexcept
        { return xyz_.count(index); }

        inline const double* get_atom_raw(const int index) const noexcept override
        { return &xyz_.at(index)(0); }

        void set_atom(const int& index, std::initializer_list<double> new_coords)
        { std::copy(new_coords.begin(), new_coords.end(), &xyz_[index](0)); }

        inline int size() const noexcept { return xyz_.size(); }

        inline const std::vector<int> get_atoms() const noexcept {
            std::vector<int> res;
            res.reserve(xyz_.size());
            for (const auto& [idx, _] : xyz_)
                res.push_back(idx);
            return res;
        }

        inline typename base_t::iterator begin() noexcept { return xyz_.begin(); }
        inline typename base_t::iterator end() noexcept { return xyz_.end(); }
        inline typename base_t::const_iterator cbegin() const noexcept { return xyz_.cbegin(); }
        inline typename base_t::const_iterator cend() const noexcept { return xyz_.cend(); }

        inline typename base_t::const_iterator find(const int& index) const noexcept { return xyz_.find(index); }
};


template <unsigned int DIM>
class BoostXyzContainer : public BasicCoordinates {
    protected:
        using parent_t = BoostXyzContainer<DIM>;
        using core_container_t = parent_t;
        using base_t = umatrix_t;
        base_t xyz_;
    
    public:
        using xyz_t = boost::numeric::ublas::matrix_row<base_t>;
        
        BoostXyzContainer() {}
        BoostXyzContainer(unsigned int natoms) : xyz_(base_t(natoms, DIM)) { }
        
        const std::string repr() const noexcept override {
            return repr_umatrix(xyz_);
        }

        inline xyz_t operator[](const int& index) noexcept
        { return xyz_t(xyz_, index); }
        inline xyz_t at(const int& index) noexcept
        { return xyz_t(xyz_, index); }

        inline const double* get_atom_raw(const int index) const noexcept override
        { return &xyz_(index, 0); }

        inline base_t& to_boost_format() noexcept 
        { return xyz_; }
        
        inline const base_t& to_boost_format() const noexcept 
        { return xyz_; }

        void set_atom(const int& index, std::initializer_list<double> new_coords)
        { std::copy(new_coords.begin(), new_coords.end(), &xyz_(index, 0)); }

        inline int size() const noexcept { return xyz_.size1(); }

        inline const std::vector<int> get_atoms() const noexcept {
            std::vector<int> res;
            res.reserve(xyz_.size1());
            for (int i = 0; i < xyz_.size1(); ++i)
                res.push_back(i);
            return res;
        }
};


template <class C>
class Boost4DAdapter : public C {
    protected:
        using parent_t = C;
        using core_container_t = typename C::core_container_t;

    public:
        using xyz_t = boost::numeric::ublas::matrix_vector_slice<typename C::core_container_t::base_t>;
        using fourD_t = typename C::xyz_t;
        
        template <class ...Args>
        Boost4DAdapter(Args &&... args) : parent_t(args...) { }

        // For treating it like a 3D vector
        inline xyz_t operator[](const int& index) noexcept
        { return xyz_t(C::xyz_, boost::numeric::ublas::slice(index, 0, 3), boost::numeric::ublas::slice(0, 1, 3)); }
        inline xyz_t at(const int& index) noexcept
        { return xyz_t(C::xyz_, boost::numeric::ublas::slice(index, 0, 3), boost::numeric::ublas::slice(0, 1, 3)); }
        
        // For access as a 4D vector
        inline fourD_t get_4d(const int& index) noexcept
        { return C::at(index); }
};


} // namespace ChemCppUtils
