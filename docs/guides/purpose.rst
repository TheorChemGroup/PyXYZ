.. _purpose-label:

Purpose of the project
======================

``pyxyz`` is a Python library written in C++ using Pybind11. This library provides several operations that can be performed on an ensemble of molecular conformations stored in the XYZ format. Typically, programs for conformational search provide results in the form of XYZ files, which need to be converted to input files for subsequent quantum chemical optimization. Before doing this, one might want to perform the following operations before generating the input files:

#. Discard conformations with excessively high energy
#. Remove duplicates based on `RMSD <https://en.wikipedia.org/wiki/Root_mean_square_deviation_of_atomic_positions>`_
#. Check for the preservation of geometry constraints and discard structures where they are violated
#. Analyze the ensemble and identify weak interactions (hydrogen bonds, etc.) that can form in the molecule. The identified contacts can be included in additional runs of the conformational search with constraints to better explore the possibilities of these interactions.

One of the biggest strengths of the ``pyxyz`` library is its ability to accurately compute the RMSD by considering all molecular graph automorphisms. This means that the calculation takes into account the equivalence of atoms, allowing for a more precise measurement of geometry similarity. For each identified automorphism, the library utilizes the Kabsch algorithm to compute RMSD. With ``pyxyz``, you can trust that your RMSD calculations are taking into account all relevant information for a more accurate result.

The ``pyxyz`` library allows solving these problems in a few lines of Python code. This library is also useful for analyzing XYZ files obtained from various molecular simulations, such as optimizations, scans, IRC, etc. Here is a basic example of how to use ``pyxyz``:

.. code-block:: python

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


For an example of extensive RMSD filtering see the `example notebook <https://gitlab.com/knvvv/pyxyz/-/blob/master/example_notebook/demo.ipynb?ref_type=heads>`_.

The Assumption
--------------

Since PyXYZ is the library for working with conformational ensembles, an assumption is made about the contents of your XYZ files:

**Each conformation in XYZ file (loaded/saved) and in Confpool object should contain the same number of atoms in the same order (e.g. if first conformation contains C1, H2, H3, but the second one has H1, C2, H3, then you get an error)**