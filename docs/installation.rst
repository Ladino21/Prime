Installation
============

Avec Anaconda
-------------

.. code-block:: bash

   git clone https://github.com/Ladino21/Prime.git
   cd Prime
   conda env create -f environment.yml
   conda activate prime

Lancer les tests
----------------

.. code-block:: bash

   python -m pytest --cov=prime

Générer la documentation
------------------------

.. code-block:: bash

   python -m sphinx docs docs/_build/html
