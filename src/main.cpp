#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <iostream>

#include <pyxyz/confpool.h>
#include <pyxyz/molproxy.h>


PYBIND11_MODULE(pyxyz_base, m) {
    py::class_<MolProxy>(m, "MolProxy")
        .def("__getitem__", &MolProxy::__getitem__)
        .def("__setitem__", &MolProxy::__setitem__)
        .def("__getattr__", &MolProxy::__getattr__)
        .def("__setattr__", &MolProxy::__setattr__)
        .def("l", &MolProxy::l)
        .def("v", &MolProxy::v)
        .def("z", &MolProxy::z)
        .def("rmsd", &MolProxy::rmsd)
        .def("get_connectivity", &MolProxy::get_connectivity)
        ;

    py::class_<Confpool>(m, "Confpool")
        .def(py::init<const py::object&>(), py::arg("copy") = py::none())
        .def("__getitem__", &Confpool::__getitem__)
        .def("__setitem__", &Confpool::__setitem__)
        .def("__getattr__", &Confpool::__getattr__)
        .def("__setattr__", &Confpool::__setattr__)
        .def("__delitem__", &Confpool::__delitem__)
        .def("__len__", &Confpool::__len__)
        .def("__iter__", &Confpool::__iter__)
        .def("__next__", &Confpool::__next__)
        .def("include_from_file", &Confpool::include_from_file)
        .def("include_from_xyz", &Confpool::include_from_xyz)
        .def("include_subset", &Confpool::include_subset)
        .def("float_from_descr", &Confpool::float_from_descr)
        .def("filter", &Confpool::filter, py::arg(), py::arg("inplace") = true)
        .def("count", &Confpool::count)
        .def("is_empty", &Confpool::is_empty)
        .def("upper_cutoff", &Confpool::upper_cutoff, py::arg(), py::arg(), py::arg("inplace") = true)
        .def("lower_cutoff", &Confpool::lower_cutoff, py::arg(), py::arg(), py::arg("inplace") = true)
        .def("sort", &Confpool::sort, py::arg(), py::arg("ascending") = true, py::arg("inplace") = true)
        .def("generate_connectivity", &Confpool::generate_connectivity)
        .def("generate_isomorphisms", &Confpool::generate_isomorphisms)
        .def("rmsd_filter", &Confpool::rmsd_filter)
        .def("get_rmsd_matrix", &Confpool::get_rmsd_matrix)
        .def("get_connectivity", &Confpool::get_connectivity)
        .def("save_xyz", &Confpool::save_xyz)
        .def("as_table", &Confpool::as_table)
        ;
}
