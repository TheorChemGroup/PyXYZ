import os, sys

__version__ = {ver}
H2KC = 627.509474063
KC2H = 1 / H2KC

mypath = os.path.dirname(os.path.realpath(__file__))
if mypath not in sys.path:
    sys.path.insert(0, mypath)
os.add_dll_directory(mypath)

from confpool import Confpool
