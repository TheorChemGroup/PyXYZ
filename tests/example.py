import os
import confpool
# import numpy as np
# import pyxyz.test
# pyxyz.test.run_tests()

if __name__ == "__main__":
    p = confpool.Confpool()
    p.include_from_file("epic.xyz")
    print("Number of molecules = {}".format(p.size))

    H2KC = 627.509474063
    KC2H = 1 / H2KC
    n_del = 0
    p["Energy"] = lambda m: float(m.descr.strip())
    p.sort("Energy")
    p.generate_connectivity(0, mult=1.3, ignore_elements=['H'], sdf_name='lolkek.sdf')
    print("Sasibaka")
    p.generate_isomorphisms()
    print("SasibakaB")
    n_del += p.rmsd_filter(0.2, energy_threshold=1*KC2H, energy_key='Energy', mirror_match=False, print_status=False)['DelCount']
    print("{} confs were filtered in total".format(n_del))
    print("Number of molecules = {}".format(p.size))
    # p.descr = lambda m: "Conf #{}; Energy = {:6f} a.u.".format(m.idx + 1, m["Energy"])
    p.save('check.xyz')
