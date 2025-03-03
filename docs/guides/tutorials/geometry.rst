.. _geometry-tutorial-label:

Geometry Analysis
=================

.. image:: TS_for_pyxyz.png
   :alt: TS geometry in the example
   :align: center


We continue working with the object ``p`` obtained in the previous tutorial. As shown in the Figure above, an explicit water molecule was added to stabilize hydrogen atom 26, but during the conformational search, the H2O could have shifted to other atoms. To determine how many structures contain the hydrogen bond of interest (H26-O27), you can run the following code:

.. code-block:: python

    p["H2O dist"] = lambda m: m.l(26, 27)
    for m in p:
        print("Length = {}".format(m["H2O dist"]))
    # Could also use
    for i in range(p.size):
        print("Length = {}".format(p[i].l(26, 27)))
        # or 
        print("Length = {}".format(p[i]["H2O dist"]))
    # Analyze the printed numbers and then
    print("Found {} good structures".format(p.count(lambda m: m["H2O dist"] < 1.8)))

Here, we used the function ``m.l(a, b)`` to access the bond lengths of a specific structure in the set (inside the lambda function and when indexing). We also used the ``count`` function to determine how many structures meet the given condition. A brief note: the convenience of accessing values by key in a loop, i.e., ``m["H2O dist"]`` or ``p[i]["H2O dist"]``, is that you can change the key's value for a specific structure, for example, ``p[i]["H2O dist"] = 123.0``, although this wasn't needed for our current task.

Next, you can reflect the presence of the desired hydrogen bond in the structure's description:

.. code-block:: python

    def quality_check(m):
        if m["H2O dist"] < 1.8:
            comment = "Nice"
        else:
            comment = "Garbage"
        return "{}; E={:3f} a.u.".format(comment, m["Energy"])

    # Print new descriptions in the console
    for m in p:
        print(quality_check(m))

    p.descr = quality_check  # Set new descriptions
    p.save('hbond_analysis.xyz')

If you need to apply more complex geometric constraints, it can be done in a single line. Bond angles and dihedral angles are computed using the functions ``m.v(a, b, c)`` and ``m.z(a, b, c, d)``, respectively:

.. code-block:: python

    hbond_condition = lambda m: m.l(25, 10) < 2.0 and m.v(24, 25, 10) > 150.0 and abs(m.z(26, 23, 24, 25)) > 120.0
    print("There are {} matches".format(p.count(hbond_condition)))
    p.filter(hbond_condition)

    min_ener = min(p["Energy"])  # p["Energy"] creates a list of floats
    p["E.Rel"] = lambda m: H2KC * (m["Energy"] - min_ener)
    p.descr = lambda m: "{}; E(rel.)={:3f} kcal/mol".format(m.descr, m["E.Rel"])
    p.save('extreme_hbond_analysis.xyz')

Aside from the complex ``hbond_condition``, the filtering part is straightforward. In the second part of the code, there are a few nuances: using ``p["Energy"]`` allows you to get a list of values for an existing key, while setting new values with ``p.descr`` or ``p["Some key"]`` allows you to access their old values.


Compute max deviation (:math:`L_\infty`) at optimal RMSD alignment
------------------------------------------------------------------

When no atoms are ignored (``ignore_elements=[]``):

.. code-block:: python

    p.generate_connectivity(0, mult=1.3)
    p.generate_isomorphisms()
    new_p0 = p[0].aligned_with(p[1]) # Align 0th onto 1st

    difference_matr = new_p0 - p[1].xyz
    row_norms = np.linalg.norm(difference_matr, axis=1)
    max_difference = np.max(row_norms)
    print(f"Max deviation = {max_difference}")

    # Save optimal RMSD alignment to SDF
    p0_mol = Molecule(p[0])
    for i in p0_mol.G.nodes:
        p0_mol.G.nodes[i]['xyz'] = new_p0[i, :]
    p1_mol = Molecule(p[1])
    (p0_mol + p1_mol).save_sdf('aligned.sdf')

When no atoms are ignored (nontrivial ``ignore_elements``):

.. code-block:: python

    p.generate_connectivity(0, mult=1.3, ignore_elements=['HCarbon'])
    p.generate_isomorphisms()
    new_p0 = p[0].aligned_with(p[1]) # Align 0th onto 1st

    nonhydrogen_atoms = np.array(p.simple_reorder)
    difference_matr = (new_p0 - p[1].xyz)[nonhydrogen_atoms]
    row_norms = np.linalg.norm(difference_matr, axis=1)
    max_difference = np.max(row_norms)
    print(f"Max deviation = {max_difference}")

    p.generate_connectivity(0, mult=1.3) # To write all atoms to SDF
    p0_mol = Molecule(p[0])
    for i in p0_mol.G.nodes:
        p0_mol.G.nodes[i]['xyz'] = new_p0[i, :]
    p1_mol = Molecule(p[1])
    (p0_mol + p1_mol).save_sdf('aligned2.sdf')
