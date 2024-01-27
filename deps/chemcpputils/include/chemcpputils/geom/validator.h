#pragma once



namespace ChemCppUtils {

// TODO: Make GeometryValidator work...

// struct GeometryValidatorSettings {
//     using value_t = double;

//     double bondlength_threshold{THRESHOLD};
//     double valence_threshold{THRESHOLD};
//     double dihedral_threshold{THRESHOLD};
//     // Store bond lengths in A and angles in radians

//     GeometryValidatorSettings() { }

//     template <class T>
//     GeometryValidatorSettings(const T& settings_container) {
//         if (settings_container.find("bondlength") != settings_container.cend())
//             bondlength_threshold = settings_container.at("bondlength");
//         if (settings_container.find("valence") != settings_container.cend())
//             valence_threshold = settings_container.at("valence") * DEG2RAD;
//         if (settings_container.find("dihedral") != settings_container.cend())
//             dihedral_threshold = settings_container.at("dihedral") * DEG2RAD;
//     }
// };

// template <bool fixed_dihedrals_only = false>
// class GeometryValidator {
//     public:
//         using settings_t = GeometryValidatorSettings;

//     protected:
//         using bond_t = std::tuple<int, int, double>;
//         std::vector<bond_t> bonds;

//         using vangle_t = std::tuple<int, int, int, double>;
//         std::vector<vangle_t> vangles;

//         using fixed_dihedral_t = std::tuple<int, int, int, int, double>;
//         std::vector<fixed_dihedral_t> fixed_dihedrals;

//         using variable_dihedral_t = std::tuple<int, int, int, int, int>; // atom_idxs, then dof_index
//         std::vector<variable_dihedral_t> variable_dihedrals;
        
//         settings_t settings;
//         bool enabled;
//         constexpr static bool print_on_failure = false;
//         constexpr static bool rapid_check = true;

//     public:
//         GeometryValidator() : settings(settings_t()), enabled(false) { }

//         template <class mol_data_t, class dofs_t, template <typename> class cp_container_t, typename cyclic_part_t, class input_settings_t = settings_t>
//         GeometryValidator(const mol_data_t& mol_data, const dofs_t& dofs, const cp_container_t<cyclic_part_t>& cyclic_parts, input_settings_t input_settings = settings_t()) {
//             // Load bond lengths
//             for (const auto& atomA : mol_data.xyz.get_atoms())
//                 for (const auto& [atomB, bond_data] : mol_data.edge_indexer.atom_data(atomA))
//                     if (atomA > atomB) {
//                         bonds.push_back(std::make_tuple(atomA, atomB, mol_data.bondlengths.at(bond_data.index)));
//                     }
//             bonds.shrink_to_fit();

//             // Load valence angles
//             for (const auto& atomB : mol_data.xyz.get_atoms())
//                 for (const auto& [atomA, _] : mol_data.edge_indexer.atom_data(atomB))
//                     for (const auto& [atomC, __] : mol_data.edge_indexer.atom_data(atomB))
//                         if (atomA > atomC)
//                             vangles.push_back(std::make_tuple(
//                                 atomA, atomB, atomC,
//                                 mol_data.polys.at(atomB).get_vangle(atomA, atomC)
//                             ));
//             vangles.shrink_to_fit();

//             // Load fixed dihedrals
//             for (int dof_index = 0; dof_index < dofs.bond_container.size(); ++dof_index) {
//                 if (dofs.doftype_container.at(dof_index) == dofs_t::dof_type_t::fixed) {
//                     const auto side_idxs = dofs.side_container.at(dof_index);
//                     const auto bond_idxs = dofs.bond_container.at(dof_index);
//                     const auto dof_value = dofs.dofvalue_container.at(dof_index);
                    
//                     fixed_dihedrals.push_back(std::make_tuple(
//                         side_idxs.first,
//                         bond_idxs.first,
//                         bond_idxs.second,
//                         side_idxs.second,
//                         dof_value
//                     ));
//                 }
//             }
//             for (const auto& cyclic_part : cyclic_parts) {
//                 const auto& cyclic_dofs = cyclic_part.access_cyclic_dofs();
//                 for (int dof_index = 0; dof_index < cyclic_dofs.size(); ++dof_index) {
//                     if (cyclic_dofs.doftype_container.at(dof_index) == cyclic_part_t::dof_type_t::fixed) {
//                         const auto dof_idxs = cyclic_dofs.fulldof_container.at(dof_index);
//                         const auto dof_value = cyclic_dofs.dofvalue_container.at(dof_index);

//                         fixed_dihedrals.push_back(std::make_tuple(
//                             std::get<0>(dof_idxs),
//                             std::get<1>(dof_idxs),
//                             std::get<2>(dof_idxs),
//                             std::get<3>(dof_idxs),
//                             dof_value
//                         ));
//                     }
//                 }
//             }
//             fixed_dihedrals.shrink_to_fit();

//             // Load variable dihedrals
//             if constexpr(!fixed_dihedrals_only) {
//                 for (int dof_index = 0; dof_index < dofs.bond_container.size(); ++dof_index) {
//                     if (dofs.doftype_container.at(dof_index) == dofs_t::dof_type_t::free) {
//                         variable_dihedrals.push_back(std::make_tuple(
//                             dofs.side_container.at(dof_index).first,
//                             dofs.bond_container.at(dof_index).first,
//                             dofs.bond_container.at(dof_index).second,
//                             dofs.side_container.at(dof_index).second,
//                             dof_index
//                         ));
//                     }
//                 }
//                 variable_dihedrals.shrink_to_fit();
//             }

//             // Load settings
//             if constexpr(std::is_base_of_v<settings_t, input_settings_t>) {
//                 settings = input_settings;
//             } else {
//                 settings = settings_t(input_settings);
//             }
//             enabled = true;
//         }

//         template <class T>
//         bool validate_lengths(T& geom) {
//             bool okay = true;
//             for (const auto [ atomA, atomB, expected_length ] : bonds) {
//                 if (abs(geom.get_distance(atomA, atomB) - expected_length) > settings.bondlength_threshold) {
//                     okay = false;
//                     if constexpr(print_on_failure)
//                         fmt::print("Distance {}-{} is {} instead of {} (threshold={})\n", atomA, atomB,
//                                     geom.get_distance(atomA, atomB),
//                                     expected_length,
//                                     settings.bondlength_threshold);
//                     if constexpr(rapid_check)
//                         return false;
//                 }
//             }
//             return okay;
//         }

//         template <class T>
//         bool validate_vangles(T& geom) {
//             bool okay = true;
//             // TODO: This is bad... Verify chirality correctness
//             for (const auto& [atomA, atomB, atomC, expected_vangle] : vangles) {
//                 if (abs(geom.get_vangle(atomA, atomB, atomC) - expected_vangle) > settings.valence_threshold) {
//                     okay = false;
//                     if constexpr(print_on_failure)
//                         fmt::print("Vangle {}-{}-{} is {} instead of {} (threshold={})\n", atomA, atomB, atomC,
//                                     geom.get_vangle(atomA, atomB, atomC),
//                                     expected_vangle,
//                                     settings.valence_threshold);
//                     if constexpr(rapid_check)
//                         return false;
//                 }
//             }
//             return okay;
//         }

//         template <class T, class D>
//         bool validate_dihedrals(T& geom, const D& dofs) {
//             bool okay = true;
//             // Fixed dihedrals
//             for (const auto [ atomA, atomB, atomC, atomD, expected_dihedral ] : fixed_dihedrals) {
//                 if (standardize_dihedral(geom.get_dihedral(atomA, atomB, atomC, atomD) -
//                     expected_dihedral) > settings.dihedral_threshold)
//                 {
//                     okay = false;
//                     if constexpr(print_on_failure)
//                         fmt::print("Fixed dihedral {}-{}-{}-{} is {} instead of {} (threshold={})\n",
//                                     atomA, atomB, atomC, atomD,
//                                     geom.get_dihedral(atomA, atomB, atomC, atomD),
//                                     expected_dihedral,
//                                     settings.dihedral_threshold);
//                     if constexpr(rapid_check)
//                         return false;
//                 }

//             }

//             // Variable dihedrals
//             if constexpr(!fixed_dihedrals_only) {
//                 for (const auto [ atomA, atomB, atomC, atomD, dof_index ] : variable_dihedrals) {
//                     if (standardize_dihedral(geom.get_dihedral(atomA, atomB, atomC, atomD) -
//                         dofs.dofvalue_container.at(dof_index)) > settings.dihedral_threshold)
//                     {
//                         okay = false;
//                         if constexpr(print_on_failure)
//                             fmt::print("Variable dihedral {}-{}-{}-{} is {} instead of {} (threshold={})\n",
//                                         atomA, atomB, atomC, atomD,
//                                         geom.get_dihedral(atomA, atomB, atomC, atomD),
//                                         dofs.dofvalue_container.at(dof_index),
//                                         settings.dihedral_threshold);
//                         if constexpr(rapid_check)
//                             return false;
//                     }
//                 }
//             }
//             return okay;
//         }

//         template <class T, class M, class D>
//         bool validate(T& geom, const M& mol_data, const D& dofs) {
//             if (!enabled)
//                 throw std::runtime_error("Validator is disabled for some reason");
//                 // TODO: return true;
//             return validate_lengths(geom) &&
//                     validate_vangles(geom) &&
//                     validate_dihedrals(geom, dofs);
//         }

//         const settings_t& get_settings() const noexcept { return settings; }

//         inline bool is_enabled() const noexcept { return enabled; }
// };


// class LocalGeometryValidator : public GeometryValidator<false> {
//     public:
//         LocalGeometryValidator() { }

//         template <class M, class D, class C>
//         LocalGeometryValidator(const M& mol_data, const D& dofs, const C& atom_idxs) { 
//             for (const auto& atomA : mol_data.xyz.get_atoms())
//                 if (atom_idxs.find(atomA) != atom_idxs.cend())
//                     for (const auto& [atomB, bond_data] : mol_data.edge_indexer.atom_data(atomA))
//                         if ((atomA > atomB) && (atom_idxs.find(atomB) != atom_idxs.cend())) {
//                             bonds.push_back(std::make_tuple(atomA, atomB, mol_data.bondlengths[bond_data.index]));
//                         }
//             bonds.shrink_to_fit();

//             for (const auto& atomB : mol_data.xyz.get_atoms())
//                 if (atom_idxs.find(atomB) != atom_idxs.cend())
//                     for (const auto& [atomA, _] : mol_data.edge_indexer.atom_data(atomB))
//                         if (atom_idxs.find(atomA) != atom_idxs.cend())
//                             for (const auto& [atomC, __] : mol_data.edge_indexer.atom_data(atomB))
//                                 if ((atomA > atomC) && ((atom_idxs.find(atomC) != atom_idxs.cend())))
//                                     vangles.push_back(std::make_tuple(
//                                         atomA, atomB, atomC,
//                                         mol_data.polys.at(atomB).get_vangle(atomA, atomC)
//                                     ));
//             vangles.shrink_to_fit();

//             throw std::runtime_error("Unable to load dihedrals for LocalGeometryValidator");
//             // for (int i = 0; i < dofs.bond_container.size(); ++i)
//             //     if ((atom_idxs.find(dofs.bond_container[i].first) != atom_idxs.cend()) &&
//             //         (atom_idxs.find(dofs.bond_container[i].second) != atom_idxs.cend()) &&
//             //         (atom_idxs.find(dofs.side_container[i].first) != atom_idxs.cend()) &&
//             //         (atom_idxs.find(dofs.side_container[i].second) != atom_idxs.cend()))
//             //         dof_idxs.push_back(i);
//             // dof_idxs.shrink_to_fit();

//             this->enabled = true;
//         }
// };

} // namespace ChemCppUtils
