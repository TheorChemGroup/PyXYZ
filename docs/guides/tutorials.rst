.. _tutorials-label:

Tutorials
=========

**Tutorial XYZs and script files** -- `Pyxyz_manual.zip <https://theorchem.ru/mediawiki/images/d/dc/Pyxyz_manual.zip>`_

As an example, let's consider conformational sets of transition states from the files ``crest_conformersA.xyz`` and ``crest_conformersB.xyz`` (see the archive). We'll examine several practical tasks that might arise in real scenarios. Note that within a single ``Confpool`` object, the number of atoms in the molecules being analyzed and the atom sequence in the imported xyz files must be identical.

The following imports are required for the work:

.. code-block:: python

    from pyxyz import Confpool, KC2H, H2KC  # Coefficients of kcal <-> Hartree conversions
    import numpy as np

For better interactivity, the library can be used not only by running code from a file but also through a Jupyter Notebook 😉

The ``pyxyz`` library defines two classes: ``Confpool``, i.e. :py:class:`pyxyz.pyxyz_base.Confpool` (usually denoted as ``p``) and ``MolProxy``, i.e. :py:class:`pyxyz.pyxyz_base.MolProxy` (usually denoted as ``m``). In all code examples, the ``Confpool`` object is named ``p``, and the MolProxy object is named ``m``. The ``Confpool`` class provides a set of methods to manipulate and analyze a collection of molecular structures. ``MolProxy`` objects serve as "pointers" to conformers of specific index in a specific ``Confpool`` object, MolProxies allow to easily get some information or perform some operations on a specific geometry.

.. toctree::
   :caption: The list of tutorials:

   tutorials/basics
   tutorials/geometry
   tutorials/advanced
