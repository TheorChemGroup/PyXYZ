# import os
# import confpool
# import numpy as np
# import pyxyz.test
# pyxyz.test.run_tests()

if __name__ == "__main__":
    from pyxyz import Confpool
    H2KC = 627.509474063
    KC2H = 1 / H2KC
    p = Confpool()
    p.include_from_file("epic.xyz")
    print(f"Initial number of conformers = {p.size}")

    p.generate_connectivity(0, mult=1.3, ignore_elements=[], sdf_name='connectivity_check.sdf')
    niso = p.generate_isomorphisms()
    print(f"Number of isomorphisms = {niso}")
    my_rmsd_matrix = p.get_rmsd_matrix(mirror_match=True, print_status=True)
    print(repr(my_rmsd_matrix))
    data = p.rmsd_filter(0.2, mirror_match=True, print_status=True, rmsd_matrix=my_rmsd_matrix) # rmsd_matrix=my_rmsd_matrix
    print(repr(data))

# Without matrix: {'DelCount': 1199, 'MinRMSD_pairA': 455, 'MinRMSD_pairB': 443, 'MinRMSD': 0.20024485691159896, 'TimeElapsed': 6287.969241, 'NRMSDCalcs': 109517, 'NSkipped': 0}
# With matrix:  {'DelCount': 1199, 'MinRMSD_pairA': 455, 'MinRMSD_pairB': 443, 'MinRMSD': 0.20024485691159896, 'TimeElapsed': 58.796413, 'NRMSDCalcs': 109517, 'NSkipped': 0}