# PyXYZ - A Python Library for Molecular Geometry Manipulation

## Introduction

`pyxyz` is a Python library written in C++ using Pybind11. This library provides several operations that can be performed on an ensemble of molecular conformations stored in the XYZ format. Typically, programs for conformational search provide results in the form of XYZ files, which need to be converted to input files for subsequent quantum chemical optimization. Before doing this, one might want to perform the following operations before generating the input files:

- Discard conformations with excessively high energy
- Remove duplicates
- Check for the preservation of geometry constraints and discard structures where they are violated
- Analyze the ensemble and identify weak interactions (hydrogen bonds, etc.) that can form in the molecule. The identified contacts can be included in additional runs of the conformational search with constraints to better explore the possibilities of these interactions.

The `pyxyz` library allows solving these problems in a few lines of Python code. This library is also useful for analyzing XYZ files obtained from various molecular simulations, such as optimizations, scans, IRC, etc. Here is a basic example of how to use `pyxyz`:

```python
from pyxyz import Confpool, KC2H

p = Confpool()
p.include_from_file("initial_set.xyz")
print(f"Initial number of conformers = {p.size}")

n_del = 0
p["Energy"] = lambda m: float(m.descr.strip())
p.sort("Energy")
n_del += p.upper_cutoff("Energy", 10.0 * KC2H)
p.generate_connectivity(0, mult=1.3, ignore_elements=[], sdf_name='connectivity_check.sdf')
niso = p.generate_isomorphisms()
print(f"Number of isomorphisms = {niso}")

rmsd_status = p.rmsd_filter(0.2, energy_threshold=1.0 * KC2H, energy_key='Energy', mirror_match=True, print_status=False)
n_del += rmsd_status['DelCount']
print(f"{n_del} conformers were filtered in total")
newp = Confpool()
newp.include_subset(p, [rmsd_status["MinRMSD_pairA"], rmsd_status["MinRMSD_pairB"]])
newp.save("rmsd_value_test.xyz")
print(f"The minimal accepted rmsd was {rmsd_status['MinRMSD']}")
print(f"Number of conformers after filtering = {p.size}")
p.save('full_set.xyz')
```

The library also provides functionality for analyzing geometric features of the conformations.

## Installation

To use this library on Linux, Python version 3.7 or higher is required. To use it on Windows, Python version 3.8 or higher is required. The library requires Numpy and Networkx Python libraries.

To install Numpy and Networkx, run the following command:

```bash
pip install numpy networkx
```

If the above command does not work, try using `pip3` instead of `pip`.

To install the library **on Linux**, run the following command in the terminal:

```bash
pip install -i https://test.pypi.org/simple/ "pyxyz<1.0"
```

To install the library **on Windows**, run the following command in the command prompt:

```bash
pip install -i https://test.pypi.org/simple/ "pyxyz>=1.0"
```

Note that in some cases, you may need to replace pip with pip3 (depending on how Python is installed on your system).

After running `pip install`, check that the installation is correct by importing the library and running the tests:

```python
import pyxyz
import pyxyz.test
pyxyz.test.run_tests()
```

When importing `pyxyz` on Linux, you may encounter an `ImportError`, which can be fixed by changing the `LD_LIBRARY_PATH` variable. The library provides instructions on how to fix this during loading (the line starts with **[WARNING]**).

The error looks like this:

```
>>> import pyxyz
[WARNING] In case you don't have gslcblas installed and get ImportError, call 'export LD_LIBRARY_PATH=/my/path/to/pyxyz:$LD_LIBRARY_PATH'
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
  File "/path/to/pyxyz/__init__.py", line 10, in <module>
    from confpool import Confpool
ImportError: libgslcblas.so.0: cannot open shared object file: No such file or directory
```

Therefore, before running Python, execute the following command to fix the `ImportError` (/my/path/to/pyxyz should be replaced with the path on your system):

```bash
export LD_LIBRARY_PATH=/my/path/to/pyxyz:$LD_LIBRARY_PATH
``
