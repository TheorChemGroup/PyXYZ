import os, sys

# __version__ = {ver}

mypath = os.path.dirname(os.path.realpath(__file__))
if "LD_LIBRARY_PATH" not in os.environ or mypath not in os.environ["LD_LIBRARY_PATH"]:
    print("[WARNING] In case you don't have gslcblas installed and get ImportError, call 'export LD_LIBRARY_PATH={}:$LD_LIBRARY_PATH'".format(mypath))

if mypath not in sys.path:
    sys.path.insert(0, mypath)

H2KC = 627.509474063
KC2H = 1 / H2KC

from .cpppart import cpppart as base

def _rmsd_interval(self, start_rmsd, end_rmsd, matr):
    min_rmsd = min(start_rmsd, end_rmsd)
    max_rmsd = max(start_rmsd, end_rmsd)
    assert matr.ndim == 2
    assert matr.shape[0] == len(self) and matr.shape[1] == len(self)

    import pandas as pd

    df = {'molA': [], 'molB': [], 'rmsd': []}
    for i in range(matr.shape[0]):
        for j in range(i):
            if matr[i, j] > min_rmsd and matr[i, j] < max_rmsd:
                df['molA'].append(i)
                df['molB'].append(j)
                df['rmsd'].append(matr[i, j])
    df = pd.DataFrame(df)
    df.sort_values(by=['rmsd'], ascending=(start_rmsd < end_rmsd), inplace=True)
    
    for _, item in df.iterrows():
        yield self[int(item['molA'])], self[int(item['molB'])], item['rmsd']

from .molgraph import Molecule

base.Confpool.rmsd_fromto = _rmsd_interval

# Load from 'base' all classes/functions that user will need
Confpool = base.Confpool
