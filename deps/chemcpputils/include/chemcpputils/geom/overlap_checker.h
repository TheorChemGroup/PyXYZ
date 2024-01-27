#pragma once


namespace ChemCppUtils {

// TODO: Make overlap checker work...

// extern std::unordered_map<std::string, double> VDW_RADII;
// extern double RADIUS_MULT, RADIUS_MULT_OPT;
// py::dict get_vdw_radii(std::string radius_type);
// void set_vdw_radii(py::dict new_radii);
// double get_radius_multiplier(std::string radius_type);
// void set_radius_multiplier(double rad_mult, std::string radius_type);

// class OverlapDetector {
//     private:
//         using check_pairs_t = std::vector<std::vector<int>> ;
//         using atoms_t = std::vector<int>;
//         using radii_t = std::vector<double>;
//         using failed_pairs_t = std::vector<std::pair<int, int>>;
//         check_pairs_t check_pairs;
//         atoms_t atoms;
//         radii_t radii;
//         std::string level;

//     public:
//         OverlapDetector() { }

//         template <class C>
//         OverlapDetector(const py::object& graph, C& coords, const std::vector<std::string>& atom_symbols, const std::string& level,
//                 const std::string multiplier_type="ringo"
//             ) :
//             level(level)
//         {
//             if constexpr(std::is_base_of_v<BasicCoordinates, C>)
//                 atoms = coords.get_atoms();
//             else
//                 std::copy(coords.cbegin(), coords.cend(), std::back_inserter(atoms));
            
//             assert(atoms.size() != 0);
//             const auto nx = Utils::PyModules::get_nx();
//             auto number_of_nodes = py::handle(graph.attr("number_of_nodes")()).cast<int>();

//             check_pairs = std::vector<std::vector<int>>(atoms.size());
//             for (int idxA = 0; idxA < atoms.size(); ++idxA) {
//                 const auto nodeA = atoms[idxA];
//                 for (int idxB = idxA + 1; idxB < atoms.size(); ++idxB) {
//                     const auto nodeB = atoms[idxB];
//                     auto shortest_path_length = py::handle(nx->attr("shortest_path_length")(graph, py::cast(nodeA), py::cast(nodeB))).cast<int>();
//                     if (shortest_path_length >= 3) {
//                         check_pairs[idxA].push_back(idxB);
//                     }
//                 }
//                 check_pairs[idxA].shrink_to_fit();
//             }
            
//             // Protect against unknown element symbols
//             for (int i = 0; i < atoms.size(); ++i) {
//                 const auto atom = atoms[i];
//                 auto symbol = atom_symbols[atom];
//                 auto it = VDW_RADII.find(symbol);
//                 if (it == VDW_RADII.end()) {
//                     std::vector<int> atoms;
//                     atoms.push_back(i);
//                     new_warning(Utils::warning_codes["UNKNOWN_ELEMENT"]+"[important]", fmt::format("The element '{}' is unknown. Setting its VdW radius to that of hydrogen atom.", symbol), atoms);
//                     VDW_RADII[symbol] = VDW_RADII.at("H");
//                 }
//             }

//             radii = radii_t(atoms.size());
//             const double radius_mult = get_radius_multiplier(multiplier_type);
//             for (int i = 0; i < atoms.size(); ++i) {
//                 const auto atom = atoms[i];
//                 auto symbol = atom_symbols[atom];
//                 auto radius = VDW_RADII.at(symbol) * radius_mult;
//                 radii[i] = radius;
//             }
//         }

//         template <class C>
//         bool operator()(C& coords) {
//             checkpoint("Enter overlap check");

//             bool accepted = true;
//             // Iterate over all pairs of points and check if their distance is less than sum of "radii"
//             for (int idxA = 0; (idxA < check_pairs.size()) && accepted; idxA++) {
//                 const auto xyzA = coords[atoms[idxA]];
//                 const auto radA = radii[idxA];
//                 for (const auto idxB : check_pairs[idxA]) {
//                     const auto xyzB = coords[atoms[idxB]];
//                     const auto radB = radii[idxB];
//                     const double distance = boost::numeric::ublas::norm_2(xyzA - xyzB);
//                     if (distance < radA + radB) {
//                         accepted = false;
//                         break;
//                     }
//                 }
//             }

//             checkpoint("Exit overlap check");
//             return accepted;
//         }
// };


} // namespace ChemCppUtils
