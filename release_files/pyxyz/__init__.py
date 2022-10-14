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
