.. _history-label:

Release notes
=============

Upgrade to the latest version:

.. code-block:: bash

    pip install --upgrade pyxyz24

1.0.22
------

Parallel RMSD filtering in :py:meth:`pyxyz.pyxyz_base.Confpool.rmsd_filter`.

Added stub file for nice code autocomplete via LSP.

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
