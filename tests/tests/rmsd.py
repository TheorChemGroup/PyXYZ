import sys, glob, ntpath, os
import numpy as np
from chemscripts.energyutils import prepare_sheet, get_energy_sheet
from chemscripts.geom import RmsdPool
import pandas as pd

MAXRMSD = 0.2

if __name__ == "__main__":
    df = pd.read_csv('atom_data.csv', sep=';')
    tot_dict = df.to_dict(orient='index')
    res = {}
    for item in tot_dict.keys():
        res[tot_dict[item]['Sym']] = tot_dict[item]['r']
    print(repr(res))
    mypool = RmsdPool()
    mypool.include('testset2.xyz', energy_func=lambda comment_line: float(comment_line.strip()))
    mypool.deduce_topology(0, mult=1.3)
    mypool.filter_rmsd(MAXRMSD, ignore_elements=['H'])
    mypool.save('check2.xyz')
