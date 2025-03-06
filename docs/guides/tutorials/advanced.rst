.. _advanced-label:

Advanced topics
===============

Constraints
-----------

As you may have noticed, the library is designed around several constraints:

#. All structures are submitted with identical atom numbering. If two structures with numberings C1, H2, H3 and H1, C2, H3 are provided, an Exception will be raised.
#. In addition to XYZ, each structure is assigned a single string ``m.descr`` and any number of floating-point numbers ``m["SomeKey"]``, which can be accessed by key (keys can only be strings). An attempt to store something other than a floating-point number by key will result in an exception (similarly for non-string descriptions of structures).
#. All structures have the same set of keys.

Keys are floats only
--------------------

Let's return to the task of analyzing the transition state from Figure 1, and suppose we want to evaluate how energetically favorable the conformations defined by the criterion ``hbond_condition(m) and m.l(26, 27) < 1.8`` are compared to other found conformations.

.. code-block:: python

   import pandas as pd
   p = Confpool()
   p.include_from_file("crest_conformersA.xyz")
   p.include_from_file("crest_conformersB.xyz")
   p["Energy"] = lambda m: float(m.descr.strip())
   p.sort("Energy")
   p.generate_connectivity(0)
   p.generate_isomorphisms()
   p.rmsd_filter(0.3)
   for m in p:
       if hbond_condition(m) and m.l(26, 27) < 1.8:
           m["MyCondition"] = 1.0  # Just 1 would give an error
       else:
           m["MyCondition"] = 0.0  # Same here with 0
   print(pd.DataFrame(p.as_table()))

As a result, we obtain a DataFrame where ``MyCondition`` reflects whether our hydrogen bond criteria are met:

::

        MyCondition     Energy
    0           0.0 -45.344433
    1           0.0 -45.343703
    2           1.0 -45.343607
    3           0.0 -45.343443
    4           0.0 -45.342388
    5           1.0 -45.342137
    ...

Here, we are using a small workaround due to the requirement that keys must be floating-point numbers. Hence, ``"MyCondition"`` is a floating-point number and not a ``bool``, for example. To avoid confusion, no implicit conversions are performed during assignment (as mentioned above, ``1.0`` works, while ``1`` does not). Another point to note is that assigning a new key value to one structure automatically initializes this key with a value of ``0.0`` for all other structures (see the third principle at the beginning of this section). Lastly, ``p.as_table()`` generates a dictionary of lists containing data for all keys.

.. _oop-advanced-label:

OOP nuances
-----------

``Confpool`` objects are created in several ways: from scratch, via copy construction, or by ``inplace=False`` calls of ``filter``, ``upper_cutoff``, ``lower_cutoff``, ``sort``, and ``rmsd_filter``:

.. code-block:: python

    p = Confpool()

    # All these calls won't modify the original pool (p)
    p_new = copy.copy(p)  # Creates a copy that references the molecular graph of p
    p_new = copy.deepcopy(p)  # Creates a copy of p with independec copy of p's molecular graph

    p_new = p.sort("Energy", inplace=False)  # Returns a modified copy of p
    res = p.upper_cutoff("Energy", 2.0 * KC2H, inplace=False)
    p_new = res['Object']
    print(f"New pool ({p_new.size}) has {res['DelCount']} fewer structures compared to the initial one ({p.size})")

    res = p.lower_cutoff("Energy", 2.0 * KC2H, inplace=False)
    p_new = res['Object']  # Returns a modified copy of p
    print(f"New pool ({p_new.size}) has {res['DelCount']} fewer structures compared to the initial one ({p.size})")

    res = p.filter(lambda m: '69' in str(m["Energy"]), inplace=False)
    p_new = res['Object']  # Returns a modified copy of p
    print(f"The nice pool ({p_new.size}) has {res['DelCount']} fewer structures compared to the initial one ({p.size})")

    res = p.rmsd_filter(0.2, inplace=False)
    p_new = res['Object']  # Returns a modified copy of p
    print(f"New pool ({p_new.size}) has {res['DelCount']} fewer structures compared to the initial one ({p.size})")
    
    # Slices can be used to create a new Confpool with some or all confromations in a differen order.
    # Don't forget to call .clone() to convert slice to an indepented Confpool object
    p_reversed = p[-1::-1].clone() # p_reversed has the same conformations in reversed order

A small comment on potential bugs: isomorphisms are copied from the old object to the new one without issue, but there may be problems with the molecular graph. To avoid bugs, before calling ``generate_isomorphisms`` for a new object, you should call ``generate_connectivity`` for it.

.. code-block:: python

   # Case 1 - OK. p_new inherits isomorphisms from p
   p_new = Confpool(p)
   p_new.rmsd_filter(0.2)  # OK if generate_connectivity and generate_isomorphisms were called for p

   # Case 2 - might be bugged. Inherit molecular graph but generate isomorphisms from scratch
   p_new = Confpool(p)
   p_new.generate_isomorphisms()
   p_new.rmsd_filter(0.2)

   # Case 3 - OK. Generate graph AND isomorphisms from scratch
   p_new = Confpool(p)
   p_new.generate_connectivity(0, mult=1.3)
   p_new.generate_isomorphisms()
   p_new.rmsd_filter(0.2)

``MolProxy`` objects contain little information and store only references to a conformer with a specific index in the ``Confpool`` object. ``MolProxy`` shouldn't be constructed by the user manually - these objects are created inside ``Confpool`` calls in several cases: index access and in functions like ``filter``, ``count``, ``__setitem__`` (key name, some function), and setter of ``descr``. See examples below:

.. code-block:: python

    m = p[0]
    for m in p: # Slices can also be used. "for m in p[1:]:"  etc.
        print(m.descr)
        if m.v(1, 2, 3) > 90.0:
            assert m['Energy'] < 123.0
        # etc...

    p.filter(lambda m: m.l(1, 2) > 2.0)
    p["E.Rel"] = lambda m: H2KC * (m["Energy"] - min_ener)
    p.descr = lambda m: "E(rel.)={:3f} kcal/mol".format(m["E.Rel"])
    # Note that in all cases the user does not have to do
    # m = MolProxy(p, 2) or something like that

Deletion
--------

It's worth noting that you can easily remove unnecessary structures and keys:

.. code-block:: python

    del p[0]
    del p[p.size - 1]
    del p["MyKey"]

This code deletes the first and last structures in the set, and then removes the ``"MyKey"`` key for all remaining structures.

There are methods to delete previously generated topology and isomorphisms:

.. code-block:: python

    p.drop_connectivity()
    p.drop_isomorphisms()
