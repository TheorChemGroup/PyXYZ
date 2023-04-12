# PyXYZ - A Python Library for Molecular Geometry Manipulation

## Introduction

`pyxyz` is a Python library written in C++ using Pybind11. This library provides several operations that can be performed on an ensemble of molecular conformations stored in the XYZ format. Typically, programs for conformational search provide results in the form of XYZ files, which need to be converted to input files for subsequent quantum chemical optimization. Before doing this, one might want to perform the following operations before generating the input files:

- Discard conformations with excessively high energy
- Remove duplicates
- Check for the preservation of geometry constraints and discard structures where they are violated
- Analyze the ensemble and identify weak interactions (hydrogen bonds, etc.) that can form in the molecule. The identified contacts can be included in additional runs of the conformational search with constraints to better explore the possibilities of these interactions.

One of the biggest strengths of the pyxyz library is its ability to accurately compute the RMSD by considering all molecular graph automorphisms. This means that the calculation takes into account the equivalence of atoms, allowing for a more precise measurement of geometry similarity. For each identified automorphism, the library utilizes the Kabsch algorithm to compute RMSD. With pyxyz, you can trust that your RMSD calculations are taking into account all relevant information for a more accurate result.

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
```

## Documentation

The Confpool class provides a set of methods to manipulate and analyze a collection of molecular structures. Here is a documentation of some of its methods:

### Include new structures

- `include_from_file(filename: str) -> int`

    This method loads structures from an XYZ file into the Confpool object. The XYZ file should contain a set of structures represented as a sequence of atoms, each with its own coordinates and optional descriptors.
    
Example usage:

```python
p = Confpool()
p.include_from_file("structures.xyz") # Load structures from an XYZ file
```

- `include_from_xyz(xyz: np.ndarray, descr: str) -> None`

    This method adds a new structure to the Confpool object, with the specified coordinates and description.

Example usage:

```python
import numpy as np

p = Confpool()
xyz = np.array([[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]) # Example coordinates
descr = "Example structure"
p.include_from_xyz(xyz, descr) # Add new structure
```

- `include_subset(other: Confpool, indices: list) -> None`

    This method adds structures from another Confpool object into the current object, given a list of indices of the structures to include.

Example usage:

```python
p1 = Confpool()
p1.include_from_file("structures1.xyz")

p2 = Confpool()
p2.include_from_file("structures2.xyz")

p1.include_subset(p2, [0, 1]) # Add first two structures from p2 into p1
```

### Data manipulation

- `sort(keyname: str, ascending=True, inplace=True) -> None or Confpool`

    This method sorts the ensemble based on the values of the key keyname. If ascending=True, the ensemble is sorted in ascending order, otherwise it is sorted in descending order. If inplace=True, the ensemble is sorted in-place, otherwise a new Confpool object is created and returned.

Example usage:

```python
# Sort the ensemble in ascending order based on the energy key
p.sort("Energy")

# Sort the ensemble in descending order based on the bond length key
p.sort("BondLength", ascending=False)

# Sort the ensemble in descending order based on the energy key and return a new Confpool object
e2 = p.sort("Energy", ascending=False, inplace=False)
```

- `filter(f: function, inplace=True) -> int or {"Object": Confpool, "DelCount": int}, f(m: MolProxy) -> bool`

    This method removes the structures from the ensemble for which the function f returns False. If inplace=True, the method modifies the Confpool object, otherwise it returns a new Confpool object with the filtered structures. The method returns the number of deleted structures if inplace=True, otherwise it returns a dictionary with keys "Object" and "DelCount". The value associated with "Object" is the new Confpool object with the filtered structures, and the value associated with "DelCount" is the number of deleted structures.

Example usage:

```python
# Define a filter function to remove structures with energies above -0.1
def filter_func(m):
    energy = m["Energy"]
    return energy <= -0.1

# Remove structures with energies above -0.1 from the ensemble in-place
n_deleted = e.filter(filter_func)

# Remove structures with energies above -0.1 from the ensemble and return a new Confpool object
p2 = p.filter(filter_func, inplace=False)
```

- `rmsd_filter(cutoff: float, mirror_match=True, energy_threshold=0.0, energy_key=None, print_status=False, inplace=True) -> dict`

    This method removes duplicates from the Confpool object based on RMSD with symmetry consideration through isomorphisms. The cutoff parameter is the threshold value of RMSD below which one of the structures will be removed. 

The following keywords are used:

- mirror_match: Determines whether to constrain the Kabsch algorithm on matrices with a positive determinant. If True, the algorithm is not constrained, resulting in a zero RMSD for mirror images. If False, the algorithm is constrained, resulting in a large RMSD for mirror images.
- energy_threshold: The threshold value for energy difference above which two structures are considered different, regardless of RMSD.
- energy_key: The key under which the energy is stored.
- print_status: Determines whether to print progress to the console.
- inplace: Determines whether to modify the current object (True) or create a new one (False).

The returned dictionary contains the following keys:

- DelCount: The number of filtered out structures.
- MinRMSD: The smallest RMSD among all the remaining structure pairs.
- MinRMSD_pairA: The index of the first structure of the pair.
- MinRMSD_pairB: The index of the second structure of the pair.
- TimeElapsed: The time in milliseconds spent on filtering.
- NRMSDCalcs: The number of RMSD calculations made.
- NSkipped: The number of RMSD calculations skipped due to the energy threshold.
Object: The Confpool object if inplace=False, otherwise None.

Example usage:

```python
p.rmsd_filter(0.2, energy_threshold=1.0 * KC2H, energy_key='Energy', print_status=True)
```
