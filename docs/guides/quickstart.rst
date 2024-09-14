.. _quickstart-label:

Quick Start
===========

All necessary actions are detailed in the Jupyter Notebook. This entire section provides commentary on the actions performed in the notebook:

**Notebook for removing duplicates** -- `Pyxyz_duplicates_demo.zip <https://theorchem.ru/mediawiki/images/6/6b/Pyxyz_duplicates_demo.zip>`_

Navigate to the folder containing the ``demo.ipynb`` file via terminal, and execute:

::

    jupyter notebook

Then, open ``demo.ipynb`` in your browser and follow the instructions in the headers and comments in the notebook.

The task of removing duplicates (which is done in ``demo.ipynb``) frequently arises during the analysis of conformational ensembles. To identify whether two structures are duplicates, we need a "similarity" metric for molecular structures. The metric commonly used for this purpose is `RMSD <https://en.wikipedia.org/wiki/Root-mean-square_deviation_of_atomic_positions>`_, where the lower the RMSD between a pair of conformers, the more similar their geometries are.

.. image:: RMSD_meaning.png
   :alt: Geometric meaning of RMSD
   :align: center

In the PyXYZ library, there is a fairly fast RMSD calculation algorithm implemented. However, a few questions remain:

1. What threshold RMSD should be selected below which pairs of structures are considered the same?
2. How can we determine the molecule's topology (bonds), which is necessary for identifying equivalent atoms?
3. How can we accelerate RMSD filtering for very large sets of conformers with minimal loss in reliability?

Solutions exist for all three questions, but they require the user to understand the underlying principles. The necessary information on each issue is provided below:

Choosing the RMSD Threshold
----------------------------

This is a critical question, because if the chosen threshold is too low, many duplicates will remain unfiltered, and if it's too high, some unique conformers will be erroneously removed. The principle of choosing an RMSD threshold is simple: 

#. Look at the RMSD distribution for all pairs of structures in the conformational ensemble. You will see a small peak of duplicate pairs near zero and a large peak of differing structures starting around 1 Å. 

#. Choose an RMSD value where the small peak disappears, but the large peak has not yet started. 

#. Look at the pairs near the threshold RMSD and ensure this won't not cause the loss of unique conformers (i.e. the conformers should be very similar).

.. image:: RMSD_cutoff_figure.png
   :alt: RMSD threshold selection for duplicate filtering
   :align: center

Defining Molecular Bonds
-------------------------

This is also a critical issue, because if the bonds in the molecule are not correctly assigned, equivalent atoms may be missed (or extra atoms may be found), leading to under- or over-estimated RMSD values. Bond assignment based on atom positions is done automatically, using covalent radii. However, it is essential to check that the bonds were indeed generated correctly, especially when some bonds appear elongated (i.e., clearly greater than the sum of covalent radii, for example, during transition state searches). The function ``generate_connectivity`` has a flag ``sdf_name`` to save the topology in a separate file, which can be opened and verified for correct bond assignments.

.. _speedup-faq-label:

Filtering Takes Too Long: How to Speed It Up
--------------------------------------------

- **Excluding Hydrogen Atoms.** This reduces the number of equivalent atoms and speeds up the RMSD calculation. To do this, replace ``ignore_elements=[]`` with ``ignore_elements=['HCarbon']`` in the ``generate_connectivity`` call.

- **Comparing Energies along with RMSD.** The ``energy_threshold`` parameter in the ``rmsd_filter`` call specifies the minimum energy difference between conformers, below which RMSD calculations can be skipped, assuming the conformers are different.

- **Excluding High-Energy Conformers.** This reduces the number of conformers to consider, and consequently, the number of RMSD calculations. To do this, reduce the energy cutoff in the ``upper_cutoff`` call from 10.0 kcal/mol to a lower value, depending on how much you trust the energy calculation method.

- **Excluding Less Interesting Structures Based on Geometry.** For example, if your molecule can form an intramolecular hydrogen bond, consider discarding all structures that do not exhibit this bond (after a DFT calculation, these structures will turn out to be high-energy anyway). How to do this and more is described in the next section.

.. - **Run it on Linux.** Experience shows that it runs faster on Linux.
