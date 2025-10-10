.. _history-label:

Release notes
=============

Upgrade to the latest version:

.. code-block:: bash

    pip install --upgrade pyxyz24


1.0.25
------

Bugfix in :py:meth:`pyxyz.pyxyz_base.Confpool.rmsd_filter`. It was removing slightly more conformers than needed because conformer can be removed if it is similar to an already deleted one. Now, the behavior is the same as in version 1.0.21 but with parallelism added.

1.0.23
------

Added ensemble compatibility checks to :py:meth:`pyxyz.pyxyz_base.Confpool.include_subset`.

Added :py:meth:`pyxyz.base_load.smallest_rmsd_pair`. Use something like this to obtain the min-RMSD pair after filtering (NOTE: this produces the indices of conformers in the ensemble **after** filtering, not before):

.. code-block:: python
   
    min_rmsd, min_pair = pyxyz.smallest_rmsd_pair(p.get_rmsd_matrix())
    print(min_rmsd, min_pair)
    # 0.3004373, (156, 168)


1.0.22
------

Parallel RMSD filtering in :py:meth:`pyxyz.pyxyz_base.Confpool.rmsd_filter`.

Added stub file for nice code autocomplete via LSP.

**Breaking change:** Removed keys ``MinRMSD``, ``MinRMSD_pairA``, ``MinRMSD_pairB`` from dictionary returned by :py:meth:`pyxyz.pyxyz_base.Confpool.rmsd_filter`. Use :py:meth:`pyxyz.base_load.smallest_rmsd_pair` since release 1.0.23

1.0.21
------

Fixed :py:meth:`pyxyz.molgraph.Molecule.set_orientation` to agree with RMSD orientation format introduced in ``1.0.20``.

Added the following methods:

#. :py:meth:`pyxyz.pyxyz_base.Confpool.extract_atoms`
#. :py:meth:`pyxyz.pyxyz_base.Confpool.reorder_atoms`
#. :py:meth:`pyxyz.pyxyz_base.Confpool.drop_connectivity`
#. :py:meth:`pyxyz.pyxyz_base.Confpool.drop_isomorphisms`

1.0.20
------

Bugfixes for :py:meth:`pyxyz.pyxyz_base.MolProxy.rmsd`, :py:meth:`pyxyz.pyxyz_base.MolProxy.align_with`, :py:meth:`pyxyz.pyxyz_base.MolProxy.aligned_with`, :py:meth:`pyxyz.pyxyz_base.Confpool.align_all_with` when topology is generated with some elements ignored.

**Breaking change:** To reproduce optimal orientation from manual RMSD calculation :py:meth:`pyxyz.pyxyz_base.MolProxy.rmsd`, one now does not have to center coordinates. Steps to reproduce optimal orientation and RMSD value **earlier**:

.. code-block:: python

    manual_rmsd, rotation, translation, reorder = p[i].rmsd(p[j])
    i_xyz: np.ndarray = p[i].xyz[reorder][p.simple_reorder]
    j_xyz: np.ndarray = p[j].xyz[p.simple_reorder]
    i_xyz -= i_xyz.mean(axis=0) # Shouldn't do this line in >=1.0.20
    i_xyz = i_xyz @ rotation
    i_xyz += translation
    differences = i_xyz - j_xyz
    reproduced_rmsd = np.sqrt(
        sum(x**2 for x in differences.flatten()) / len(p.simple_reorder))    
    assert abs(manual_rmsd - reproduced_rmsd) < 1e-10

Steps to reproduce optimal orientation and RMSD value **now**:

.. code-block:: python

    manual_rmsd, rotation, translation, reorder = p[i].rmsd(p[j])
    i_xyz: np.ndarray = p[i].xyz[reorder][p.simple_reorder]
    j_xyz: np.ndarray = p[j].xyz[p.simple_reorder]
    i_xyz = i_xyz @ rotation
    i_xyz += translation
    differences = i_xyz - j_xyz
    reproduced_rmsd = np.sqrt(
        sum(x**2 for x in differences.flatten()) / len(p.simple_reorder))    
    assert abs(manual_rmsd - reproduced_rmsd) < 1e-10

Also, added methods :py:meth:`pyxyz.pyxyz_base.Confpool.get_isomorphisms_group`, :py:meth:`pyxyz.pyxyz_base.Confpool.repr_isomorphisms_group`, :py:meth:`pyxyz.pyxyz_base.Confpool.get_isomorphisms_list` for more convenient analysis of isomorphism group using SageMath.
