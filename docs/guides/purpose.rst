.. _purpose-label:

Purpose of the project
======================

``pyxyz`` is a Python library written in C++ using Pybind11. This library provides several operations that can be performed on an ensemble of molecular conformations stored in the XYZ format. Typically, programs for conformational search provide results in the form of XYZ files, which need to be converted to input files for subsequent quantum chemical optimization. Before doing this, one might want to perform the following operations before generating the input files:

#. Discard conformations with excessively high energy
#. Remove duplicates based on `RMSD <https://en.wikipedia.org/wiki/Root_mean_square_deviation_of_atomic_positions>`_
#. Check for the preservation of geometry constraints and discard structures where they are violated
#. Analyze the ensemble and identify weak interactions (hydrogen bonds, etc.) that can form in the molecule. The identified contacts can be included in additional runs of the conformational search with constraints to better explore the possibilities of these interactions.

One of the biggest strengths of the ``pyxyz`` library is its ability to accurately compute the RMSD by considering all molecular graph automorphisms. This means that the calculation takes into account the equivalence of atoms, allowing for a more precise measurement of geometry similarity. For each identified automorphism, the library utilizes the Kabsch algorithm to compute RMSD. With ``pyxyz``, you can trust that your RMSD calculations are taking into account all relevant information for a more accurate result.

The ``pyxyz`` library allows solving these problems in a few lines of Python code. This library is also useful for analyzing XYZ files obtained from various molecular simulations, such as optimizations, scans, IRC, etc.

See basic usage example at `GitLab page <https://gitlab.com/knvvv/pyxyz>`_.

For an example of extensive RMSD filtering see the `example notebook <https://gitlab.com/knvvv/pyxyz/-/blob/master/example_notebook/demo.ipynb?ref_type=heads>`_.

The Assumption
--------------

Since PyXYZ is the library for working with conformational ensembles, an assumption is made about the contents of your XYZ files:

**Each conformation in XYZ file (loaded/saved) and in Confpool object should contain the same number of atoms in the same order (e.g. if first conformation contains C1, H2, H3, but the second one has H1, C2, H3, then you get an error)**
