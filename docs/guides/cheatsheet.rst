.. _cheatsheet-label:

Cheatsheet
==========


Add conformers
--------------

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0

   * - :py:meth:`pyxyz.pyxyz_base.Confpool.include_from_file`
     - From XYZ file
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.include_from_xyz`
     - From NumPy matrix
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.include_subset` or just use copy constructor from :ref:`oop-advanced-label`
     - From another Confpool


Reorder and filter conformers
-----------------------------

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0

   * - :py:meth:`pyxyz.pyxyz_base.ConfpoolSlice.clone`
     - Slice to an independent Confpool
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.sort`
     - Sort
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.filter`
     - Filtering by custom condition
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.rmsd_filter`
     - RMSD filtering
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.upper_cutoff`
     - Remove structures where the key is too high
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.lower_cutoff`
     - Remove structures where the key is too low


Reorder and remove atoms
------------------------

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0

   * - :py:meth:`pyxyz.pyxyz_base.Confpool.extract_atoms`
     - Extract some atoms in specific order and remove others
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.reorder_atoms`
     - Permute atoms


RMSD utilities
--------------

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0
     
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.generate_connectivity`
     - Generate molecular graph
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.get_connectivity`
     - Access molecular graph
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.generate_isomorphisms`
     - Generate molecular graph symmetries
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.get_num_isomorphisms`
     - Get the number of molecular graph symmetries
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.get_isomorphisms_list`
     - Get molecular graph symmetries as a list of permutations
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.get_rmsd_matrix`
     - Calculate RMSD matrix of all pairs of conformers
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.rmsd_fromto`
     - Iterate over all pairs of conformers whose RMSD is within a given range
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.rmsd`
     - Calc RMSD value for a given pair of conformers
   * - :py:meth:`pyxyz.molgraph.Molecule.set_orientation`
     - Align conformers for optimal RMSD

Analyze
-------

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0
     
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.float_from_descr`
     - Extract floats from conformer description
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.count`
     - Count conformers satisfying a condition 
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.as_table`
     - Dump keys and values as Python dict
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.l`
     - Calc distance between atoms
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.v`
     - Calc angle between atoms
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.z`
     - Calc dihedral between atoms
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.xyz`
     - Read/set coordinates of a given conformer
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.repr_isomorphisms_group`
     - Analyze isomorphism group using SageMath 

Structure editing
-----------------

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0
     
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.align_all_with`
     - Align all conformations with a given one
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.aligned_with`
     - Align conformation with a given one (as a new matrix)
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.align_with`
     - Align conformation with a given one (modify coordinates)
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.make_centered`
     - Center all conformations in Confpool
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.centered`
     - Center a conformation (as a new matrix)
   * - :py:meth:`pyxyz.pyxyz_base.MolProxy.make_centered`
     - Center a conformation (modify coordinates)

Save
----

.. list-table::
   :widths: 60 40
   :header-rows: 0
   :stub-columns: 0
     
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.save_xyz`
     - Save XYZ
   * - :py:meth:`pyxyz.pyxyz_base.Confpool.save_sdf`
     - Save SDF
