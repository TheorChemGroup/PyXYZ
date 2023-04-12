# PyXYZ - A Python Library for Molecular Geometry Manipulation

## Introduction

`pyxyz` is a Python library written in C++ using Pybind11. This library provides several operations that can be performed on an ensemble of molecular conformations stored in the XYZ format. Typically, programs for conformational search provide results in the form of XYZ files, which need to be converted to input files for subsequent quantum chemical optimization. Before doing this, one might want to perform the following operations before generating the input files:

- Discard conformations with excessively high energy
- Remove duplicates
- Check for the preservation of geometry constraints and discard structures where they are violated
- Analyze the ensemble and identify weak interactions (hydrogen bonds, etc.) that can form in the molecule. The identified contacts can be included in additional runs of the conformational search with constraints to better explore the possibilities of these interactions.

One of the biggest strengths of the `pyxyz` library is its ability to accurately compute the RMSD by considering all molecular graph automorphisms. This means that the calculation takes into account the equivalence of atoms, allowing for a more precise measurement of geometry similarity. For each identified automorphism, the library utilizes the Kabsch algorithm to compute RMSD. With `pyxyz`, you can trust that your RMSD calculations are taking into account all relevant information for a more accurate result.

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

For an example of extensive RMSD filtering see the [example notebook](./example_notebook/demo.ipynb).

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

The methods of the `pyxyz` class methods are documented in this section following this scheme:

`Function name (argument name: argument type, optional argument name = default value) -> return value type`

The `pyxyz` library defines two classes: `Confpool` (usually denoted as `p`) and `MolProxy` (usually denoted as `m`). In all examples, the `Confpool` object is named `p`, and the `MolProxy` object is named `m`.

The `Confpool` class provides a set of methods to manipulate and analyze a collection of molecular structures. `Confpool` object are created in several ways:

```python
# Confpools are created from scratch, as copies or by inplace=False calls of filter, upper_cutoff, lower_cutoff, sort, rmsd_filter
p = Confpool()
p = Confpool(other_pool)
p = other_pool.rmsd_filter(0.2, inplace=False)['Object']
```

`MolProxy` objects contain little information and store only references to an individual conformer with a specific index in `Confpool` object. `MolProxy` objects are used in several cases:

```python
# MolProxies are accessed via __getitem__(int) and __iter__()
m = p[0]
for m in p:
    print(m.descr)
    if m.v(1, 2, 3) > 90.0:
        m['Energy'] = 123.0
    # etc...

# MolProxies are also used in functions filter, count, __setitem__(key name, some function) and __setattr__("descr", some function)
p.filter(lambda m: m.l(1, 2) > 2.0)
p["E.Rel"] = lambda m: H2KC * (m["Energy"] - min_ener)
p.descr = lambda m: "E(rel.)={:3f} kcal/mol".format(m["E.Rel"])
```

Here is a documentation on methods available for `Confpool` and `MolProxy` classes.

### Confpool - Include new structures

- `include_from_file(filename: str) -> int`

    This method loads conformers from an XYZ file into the `Confpool` object. The XYZ file should contain a set of conformers represented as a sequence of atoms, each with its own coordinates and optional descriptors.
    
Example usage:

```python
p = Confpool()
p.include_from_file("structures.xyz") # Load structures from an XYZ file
```

- `include_from_xyz(xyz: np.ndarray, descr: str) -> None`

    This method adds a new conformer to the `Confpool` object, with the specified coordinates and description.

Example usage:

```python
import numpy as np

p = Confpool()
xyz = np.array([[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]) # Example coordinates
descr = "Example structure"
p.include_from_xyz(xyz, descr) # Add new structure
```

- `include_subset(other: Confpool, indices: list) -> None`

    This method adds structures from another `Confpool` object into the current object, given a list of indices of the structures to include.

Example usage:

```python
p1 = Confpool()
p1.include_from_file("structures1.xyz")

p2 = Confpool()
p2.include_from_file("structures2.xyz")

p1.include_subset(p2, [0, 1]) # Add first two structures from p2 into p1
```

### Confpool - Data manipulation

- `sort(keyname: str, ascending=True, inplace=True) -> None or Confpool`

    This method sorts the ensemble based on the values of the key `keyname`. If `ascending=True`, the ensemble is sorted in ascending order, otherwise it is sorted in descending order. If `inplace=True`, the ensemble is sorted in-place, otherwise a new `Confpool` object is created and returned.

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

    This method removes the structures from the ensemble for which the function `f` returns `False`. If `inplace=True`, the method modifies the `Confpool` object, otherwise it returns a new `Confpool` object with the filtered structures. The method returns the number of deleted structures if `inplace=True`, otherwise it returns a dictionary with keys `'Object'` and `'DelCount'`. The value associated with `'Object'` is the new Confpool object with the filtered structures, and the value associated with `'DelCount'` is the number of deleted structures.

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

    This method removes duplicates from the `Confpool` object based on RMSD with symmetry consideration through isomorphisms. The `cutoff` parameter is the threshold value of RMSD below which one of the structures will be removed. 

The following keywords are used:

- `mirror_match`: Determines whether to constrain the Kabsch algorithm on matrices with a positive determinant. If `True`, the algorithm is not constrained, resulting in a zero RMSD for mirror images. If `False`, the algorithm is constrained, resulting in a large RMSD for mirror images.
- `energy_threshold`: The threshold value for energy difference above which two structures are considered different, regardless of RMSD. The use of `energy_threshold` is one of the ways to accelerate RMSD filtering.
- `energy_key`: The key under which the energy is stored.
- `print_status`: Determines whether to print progress to the console.
- `inplace`: Determines whether to modify the current object (`True`) or create a new one (`False`).

The returned dictionary contains the following keys:

- `DelCount`: The number of filtered out structures.
- `MinRMSD`: The smallest RMSD among all the remaining structure pairs.
- `MinRMSD_pairA`: The index of the first structure of the pair.
- `MinRMSD_pairB`: The index of the second structure of the pair.
- `TimeElapsed`: The time in milliseconds spent on filtering.
- `NRMSDCalcs`: The number of RMSD calculations made.
- `NSkipped`: The number of RMSD calculations skipped due to the energy threshold.
- `Object:` The `Confpool` object if `inplace=False`, otherwise `None`.

Example usage:

```python
p.rmsd_filter(0.2, energy_threshold=1.0 * KC2H, energy_key='Energy', print_status=True)
```

- `upper_cutoff(key: str, cutoff: float, inplace=True) -> int or {"Object": Confpool, "DelCount": int}`

    This method removes from the pool the structures for which the value of the `key` attribute is greater than the maximum value of the `key` attribute in the pool by more than `cutoff`. If `inplace` is `True`, the pool is modified directly and the method returns the number of structures that were removed. If `inplace` is `False`, a new `Confpool` object is returned with the remaining structures, along with the number of structures that were removed as a dictionary.

Example usage:

```python
p.upper_cutoff("Energy", 2.0 * KC2H, inplace=True)
```

- `lower_cutoff(key: str, cutoff: float, inplace=True) -> int or {"Object": Confpool, "DelCount": int}`

    This method removes from the pool the structures for which the value of the key attribute is less than the minimum value of the key attribute in the pool by more than `cutoff`. If `inplace` is `True`, the pool is modified directly and the method returns the number of structures that were removed. If `inplace` is `False`, a new `Confpool` object is returned with the remaining structures, along with the number of structures that were removed as a dictionary.

Example usage:

```python
p_new = p.lower_cutoff("Energy", 1.0, inplace=False)
```

- `float_from_descr(keyname: str, i: int) -> None`

    This method creates a new key with the name `keyname` in the `Confpool` object, where the value of the key is set to the `i`-th floating-point number of the description of each structure. The floating-point numbers are enumerated from 1.

Example usage:

```python
# Extracts the number -1.23 from the description "Energy=-1.23"
p.float_from_descr("Energy", 1)
```

- `count(f: function) -> int, f(m: MolProxy) -> bool`

    Counts the number of structures in the `Confpool` for which the function `f` returns `True`.

Example usage:

```python
p = Confpool()
# add some molecules to p

hbond_condition = lambda m: m.l(25, 10) < 2.0 and m.v(24, 25, 10) > 150.0 and abs(m.z(26, 23, 24, 25)) > 120.0
hbonds_count = p.count(hbond_condition)
print("Number of molecules with hydrogen bonds:", hbonds_count)
```

- `save(filename: str) -> None`

    Saves the structures and their descriptions to the file specified by `filename`. The order of structures in the file corresponds to their sequence in the `Confpool` object.

Example usage:

```python
p = Confpool()
# add some conformers to p
p.save("my_conformers.xyz")
```

- `as_table() -> dict`

    Generates a dictionary where the keys are the same as the keys in the `Confpool` object. Each key in the dictionary is associated with a list of floating-point numbers - the values of the key for each structure in the `Confpool`.

Example usage:

```python
p = Confpool()
# add structures and assign keys "Energy" and "CC_length"
table = p.as_table()
print(table)
# Prints something like "{'Energy': [-1.0, -2.0, -3.0], 'CC_length': [2.2, 1.8, 1.6]}"
```

- `get_rmsd_matrix(mirror_match=True, print_status=False) -> np.ndarray`

    This method calculates the RMSD matrix for all pairs of structures in `Confpool` object. The resulting matrix is a numpy array with shape `(p.size, p.size)`. The optional arguments are as follows:

- `mirror_match`: Whether to constrain the Kabsch algorithm to matrices with positive determinants. If `True`, the algorithm will not constrain, resulting in a zero RMSD for mirror reflections. If `False`, the algorithm will constrain, resulting in a large RMSD for mirror reflections.
- `print_status`: Whether to print progress updates to the console.

Example usage:

```python
my_rmsd_matrix = p.get_rmsd_matrix(mirror_match=True, print_status=False)
```

- `generate_connectivity(i: int, ignore_elements=[], mult=1.0, sdf_name=None, add_bonds=[], remove_bonds=[]) -> None`

    This method generates the molecular graph based on the `i`-th geometry of the `Confpool` object. Atoms are assumed to be bonded if the distance between them is less than the sum of their covalent radii multiplied by the `mult` factor. All atoms of elements listed in the `ignore_elements` parameter are excluded from the RMSD calculations. The `ignore_elements` parameter can take a list of element symbols such as `'H'` or `'F'`. Additionally, the `'HCarbon'` option can be specified in the `ignore_elements` parameter to exclude only hydrogen atoms bonded only to carbon atoms. 
    
    If the `sdf_name` parameter is provided, the coordinates and bonds will be written to an SDF file with that name. The `add_bonds` and `remove_bonds` parameters can be used to add or remove specific bonds, respectively, after the initial connectivity has been generated.

Example usage:

```python
p.generate_connectivity(0, mult=1.3, ignore_elements=['H'], sdf_name='connectivity_check.sdf')
# or
p.generate_connectivity(1, ignore_elements=['HCarbon'], add_bonds=[[1, 2], [3, 4]], sdf_name='connectivity_check.sdf')
```

- `generate_isomorphisms() -> int`

    This method generates the automorphisms of the molecular graph obtained in the previous call of `generate_connectivity`. It returns the number of identified automorphisms.

Example usage:

```python
niso = p.generate_isomorphisms()
print(f"Number of isomorphisms = {niso}")
```

- `get_connectivity() -> networkx.Graph`

    Provides access to a molecular graph of bonds between atoms in the `Confpool` object. The graph a `networkx.Graph` object with node attributes `symbol` on each atom. The returned graph is modifiable. This graph is used by `generate_isomorphisms` and becomes accessible only after calling `generate_connectivity`.

Example usage:

```python
# Generate molecular graph based on interatomic distances in the first conformer
p.generate_connectivity(0, mult=1.3, ignore_elements=[], sdf_name='connectivity_check.sdf')

# Access the molecular graph
molgr = p.get_connectivity()
if not molgr.has_edge(1, 2):
    molgr.add_edge(1, 2)

# Get automorphisms based on the modified molecular graph
p.generate_isomorphisms()
```

### Confpool - Magic methods

- `__getitem__(arg: int/str) -> MolProxy/list`

    This method allows retrieving data using the square bracket notation, similar to a Python dictionary or list. If an integer is passed as the `arg`, it returns the `MolProxy` object of the molecule with that index. If a string is passed, it returns a list of values associated with the specified key.

Example usage:

```python
# Retrieve MolProxy object for molecule at index 0
mol = p[0]

# Retrieve list of values associated with the 'BondLength' key
bond_lengths = p['BondLength']
```

- `__setitem__(key: str, value: function) -> None, value(m: MolProxy) -> float`

    This method allows creating or modifying values associated with a given key using the square bracket notation. On the right side of the equal sign, a function is passed that takes a MolProxy object as input and returns a new value for the key. The function can access the old value associated with the key.

Example usage:

```python
# Compute distance C26-O27
p['CO_distance'] = lambda m: m.l(26, 27)
```

- `__getattr__(attr: str) -> int (if attr == 'size') or list of str (if attr == 'atom_symbols')`

    This method allows retrieving attributes using the dot notation. If the attribute is `'size'`, it returns the number of structures in the `Confpool` object. If the attribute is `'atom_symbols'`, it returns a list of atom symbols present in the Confpool.

Example usage:

```python
# Print the size of the Confpool
print(f"Containing {p.size} conformers")

# Get the list of atom symbols in the Confpool
symbols = p.atom_symbols
```

- `__setattr__(attr: str, value: function) -> None, value(m: MolProxy) -> str`

    This method allows changing attributes using the dot notation. It can be used to set the description of structures. Any other usage of `__setattr__` will raise an error. The value argument should be a function that takes a MolProxy object and returns a string, which will be the new description of the molecule. Inside the value function, it is possible to access the old description of the molecule.

    This method allows modifying an attribute of the `Confpool` object using the dot notation. The only two attributes that can be modified using this method are `'descr'` and `'atom_symbols'`. Any other usage of `__setattr__` will raise an error. If the attribute is `'descr'`, the value passed must be a function that takes a `MolProxy` object as argument and returns a string with the new description. If the attribute is `'atom_symbols'`, the value passed must be a list of strings with the atomic symbols in the correct order for the conformers in the `Confpool`.

Example usage:

```python
p = Confpool()

# Set the atomic symbols for the conformers in the Confpool
p.atom_symbols = ["C", "C", "O", "H", "H", "H", "H", "H", "H", "H"]

# After loading some conformers, it's possible to set/update descriptions
p.descr = lambda m: f"New description based on old description '{m.descr}'"
```

- `__delitem__(key: int/str) -> None`

    This method allows deleting data using the `'del'` statement and the square bracket notation. If an integer is passed as the argument, it deletes the conformer with that index. If a string is passed, it deletes the key from the `Confpool`.

Example usage:

```python
# Delete the molecule at index 0
del p[0]

# Delete the 'BondLength' key from the Confpool
del p['BondLength']
```

### MolProxy - Basic geometry analysis

`MolProxy` is a convenience class that provides methods for accessing geometric data and properties of individual conformers in a `Confpool` object. Here is the documentation for the methods:

- `l(a: int, b: int) -> float`

    Calculates the bond length between atoms with indices `a` and `b`. The indexing of atoms starts with 1. The method returns the bond length as a float.

Example usage:

```python
length = p[0].l(1, 2)
print(f"The 1-2 bond length in the first conformer is {length:.3f}")
```

- `v(a: int, b: int, c: int) -> float`

    Calculates the bond angle between three atoms with indices `a`, `b`, and `c`. The indexing of atoms starts with 1. The method returns the bond angle in degrees as a float.

Example usage:

```python
angle = p[0].v(1, 2, 3)
print(f"The first conformer has bond angle between atoms 1, 2, and 3 equal to {angle:.2f} degrees")
```

- `z(a: int, b: int, c: int, d: int) -> float`

    Calculates the dihedral angle between four atoms with indices `a`, `b`, `c`, and `d`. The indexing of atoms starts with 1. The method returns the dihedral angle in degrees as a float.

Example usage:

```python
dihedral = p[0].z(1, 2, 3, 4)
print(f"The first conformer has dihedral angle between atoms 1, 2, 3, and 4 equal to {dihedral:.2f} degrees")
```

- `rmsd(other: MolProxy, mirror_match: bool = True) -> Tuple[float, np.ndarray, np.ndarray]`

    Calculates the RMSD between the structure in the current `MolProxy` and the stucture in the `other` MolProxy object. The method returns a tuple with the following elements:

- `rmsd`: the RMSD value between the two structures as a float.
- `rotation_matrix`: as a 3x3 numpy array of floats, the rotation matrix for transforming the current structure for the optimal overlap with the `other` structure.
- `other_center`: the centroid of the `other` structure, as a 3-element numpy array of floats.

    The `rmsd` method accepts one optional argument:

- `mirror_match`: a boolean flag determining whether to constrain the Kabsch algorithm on matrices with a positive determinant. If `True`, the algorithm is not constrained, resulting in a zero RMSD for mirror refletions. If `False`, the algorithm is constrained, resulting in a large RMSD for mirror refletions. By default, this argument is set to `True`.

Example usage:

```python
mol1 = p[0]
mol2 = p[1]

# Calculate the RMSD between the two structures
rmsd_val, rot_matrix, other_center = mol1.rmsd(mol2)
print(f"The RMSD between mol1 and mol2 is {rmsd_val:.3f}")

# Calculate the RMSD between the two structures without mirrored match constraint
rmsd_val, rot_matrix, other_center = mol1.rmsd(mol2, mirror_match=False)
print(f"The RMSD between mol1 and mol2 (without mirrored match constraint) is {rmsd_val:.3f}")
```

### MolProxy - Magic methods

- `__getitem__(key: str) -> float`

    This method allows the user to retrieve the value of a `key` for a specific conformer within the `Confpool` object. The `key` must be a string. If the `key` does not exist, an exception will be thrown. For example, if `m` is a `MolProxy` object and the key 'Energy' exists in the `Confpool`, the value of that key can be retrieved using `m['Energy']`.

Example usage:

```python
print(f"The energy of the first conformer is {p[0]["Energy"]}")
```

- `__setitem__(key: str, value: float) -> None`

    This method allows the user to set the value of a key for a specific conformer within the `Confpool` object. The `key` must be a string and the `value` must be a float. If the `key` does not exist, it will be created and set to zero for all other conformers in the `Confpool` object. For example, if `m` is a MolProxy object and the key `'Energy'` exists for that conformer, the value of that key can be set by using `m["Energy"] = -1.0`.

- `__getattr__(attr: str) -> np.ndarray (if attr == "xyz") or str (if attr == "descr") or int (if attr == "idx")`

    This method allows the user to retrieve the value of an attribute for a specific conformer within the `Confpool` object using dot notation. There are three possible attributes that can be retrieved: `'xyz'`, `'descr'`, or `'idx'`. If `attr` is equal to `'xyz'`, a numpy array containing the `x`, `y`, and `z` coordinates of the atoms in the conformer is returned. If `attr` is equal to `'descr'`, the description of the conformer is returned as a string. If `attr` is equal to `'idx'`, the index of the conformer in the `Confpool` object is returned as an integer. For example, if `m` is a MolProxy object, the description of that conformer can be retrieved using `m.descr`.

- `__setattr__(attr: str, value: str) -> None`

    This method allows the user to set the value of an attribute for a specific conformer within the `Confpool` object using dot notation. There is only one attribute that can be set using this method: `'descr'`. The value must be a string, representing the new description of the conformer. For example, if `m` is a `MolProxy` object, the description of that conformer can be set using `m.descr = "New description"`.

## Build from source

These build instructions may be useful (1) if you want to add a new function to `pyxyz` or found a bug, (2) if you need to build the library for a new Python version or non-standard operating system, (3) if you want to learn how to create Python modules using pybind11/C++.

When uploading to `pyxyz` on pypi, a slightly unusual versioning convention is used: `a.b.c`, where `a` is 1 (for Windows) or 0 (for Linux), `b` is the Python version (37, 38, 39, or 310), and `c` is the version of the library code. For example, `pyxyz` version `1.310.3` is built to work on Windows with Python 3.10 (and the code revision number is 3). When you want to upload a new code revision to pypi, increase the revision number (`c`) in the setup.py file (in the `release_files` and `setup.py` directories):

```python
version='1.3{ver}.1', # here the version is 1 (the rightmost digit)
```

The Linux build has been tested with GCC 10.3.1, and the Windows build - with GCC 12.1.0.

### On Linux

Prerequisites: make, cmake, g++, gsl, boost, pkg-config. To build the library on a single computer without the goal of distributing it (for performing a specific task or during development), do the following:

```bash
git clone --recurse-submodules https://gitlab.com/knvvv/pyxyz.git
cd pyxyz
python build_script.py 8 # Eight corresponds to x in Python3.x version (can be 8, 9, or 10)
cd release
pip install .
```

Done!

If the task is to upload the library to PyPI, then conda will also be needed, in which separate environments with different versions of Python must be created:

```bash
conda create -n py38 python=3.8 -y
conda activate py38
pip install numpy twine
conda deactivate
# Repeat for Python3.x (x = 7, 9, 10)
```

Thus, four environments should be created: `py37`, `py38`, `py39`, and `py310`. Then download the source code:

```bash
git clone --recurse-submodules https://gitlab.com/knvvv/pyxyz.git
cd pyxyz
```

Then, for each version of Python, build the library and upload the corresponding version to PyPI:

```bash
conda activate py38
python build_script.py 8 # Eight corresponds to x in Python3.x version
cd release
python setup.py sdist
twine upload --repository testpypi dist/* # Enter login and password
conda deactivate
```

Repeat the same for the remaining Python versions.

After running twine, you will be given a link like https://test.pypi.org/project/pyxyz/0.310.3/, where you can see the command to download the just built version. Moreover, by analogy with command below you can write a universal command to install regardless of the Python version.

```bash
pip install -i https://test.pypi.org/simple/ "pyxyz<1.0"
```

### On Windows

Install MSYS2 from the link provided (click on 32-bit or 64-bit and then download the latest exe-file `msys2-x86_64-???.exe`). After installation, launch the MSYS2 MinGW x64 terminal from the Start menu and install some prerequisites:

```bash
pacman -Syu
pacman -S --needed base-devel mingw-w64-x86_64-toolchain
pacman -S mingw-w64-x86_64-gsl mingw-w64-x86_64-boost mingw-w64-x86_64-cmake mingw-w64-x86_64-pybind11 git
```

It should be noted that MSYS2 and the libraries just installed are only necessary for building `pyxyz` on Windows, but not required for its usage.

You also need to have Anaconda (or Miniconda) installed. Find the location of the conda.exe file and add the following line to the C:\msys64\home*myusername*.bash_profile file:

```bash
eval "$('/c/tools/Anaconda3/Scripts/conda.exe' 'shell.bash' 'hook')"
```

Make sure to check the path to conda.exe!
As with Linux, there may be two options for building: for your own computer or for uploading to PyPI. The instructions for building on your own computer are:

```bash
git clone --recurse-submodules https://gitlab.com/knvvv/pyxyz.git
cd pyxyz
python winbuild_script.py 8 # Eight corresponds to x in the version Python3.x (could be 8, 9, or 10)
cd release
pip install .
```

Done! Now you can even call `pyxyz` from the Anaconda command line (outside of MSYS2).

As with Linux, if the task is to upload the library to PyPI, separate conda environments will be needed with different Python versions:

```bash
conda create -n py38 python=3.8 -y
conda activate py38
pip install numpy twine
conda deactivate

Repeat for Python3.x (x = 9, 10)
conda create -n py39 python=3.9 -y
conda activate py39
pip install numpy twine
conda deactivate

conda create -n py310 python=3.10 -y
conda activate py310
pip install numpy twine
conda deactivate
```

Thus, three environments should be created: `py38`, `py39`, and `py310`. Then download the source code:

```bash
git clone --recurse-submodules https://gitlab.com/knvvv/pyxyz.git
cd pyxyz
```

Then, for each Python version, build the library and upload the corresponding version to PyPI. The steps for uploading to PyPI should be done not in MSYS2, but in a regular Anaconda command line, because MSYS2 hangs on the password input stage when uploading through twine.

```bash
conda activate py38
python winbuild_script.py 8 # Eight corresponds to x in the version Python3.x
conda deactivate

In a separate Anaconda command line window (not MSYS2):
conda activate py38
cd mypath/pyxyz/release
python setup.py sdist
twine upload --repository testpypi dist/* # Enter login and password
conda deactivate
```

Repeat these steps for Python versions 3.9 and 3.10. The universal link for downloading on Windows is created according to the following principle:

```bash
pip install -i https://test.pypi.org/simple/ "pyxyz>=1.0"
```
