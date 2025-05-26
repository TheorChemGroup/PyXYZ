.. _installation-label:

Installation
============

Make sure that you are on Linux (x86\_64) and your Python version is \>= 3.8. For now, we require numpy \< 2.0.0.

.. code-block:: bash

    $ python --version
    Python 3.12.2
    # In this example, 3.12 is newer than 3.8

PyXYZ can be installed using this command:

.. code-block:: bash

    pip install --upgrade pyxyz24

Test your installation:

.. code-block:: python

    >>> import pyxyz.test
    >>> pyxyz.test.run_tests()
    Running tests...
    All tests completed successfully:
    ✔ 1) load_hydrogen
    ...
    ✔ 10) geom_analysis
    >>>
