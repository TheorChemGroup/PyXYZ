import os, sys

__version__ = {ver}

mypath = os.path.dirname(os.path.realpath(__file__))
if "LD_LIBRARY_PATH" not in os.environ or mypath not in os.environ["LD_LIBRARY_PATH"]:
    print("[WARNING] In case you don't have gslcblas installed and get ImportError, call 'export LD_LIBRARY_PATH={}:$LD_LIBRARY_PATH'".format(mypath))

if mypath not in sys.path:
    sys.path.insert(0, mypath)

H2KC = 627.509474063
KC2H = 1 / H2KC

from confpool import Confpool

def _rmsd_interval(self, min_rmsd, max_rmsd, matr):
    assert matr.ndim == 2
    assert matr.shape[0] == len(self) and matr.shape[1] == len(self)

    for i in range(matr.shape[0]):
        for j in range(i):
            if matr[i, j] > min_rmsd and matr[i, j] < max_rmsd:
                yield self[i], self[j]

Confpool.rmsd_interval = _rmsd_interval
