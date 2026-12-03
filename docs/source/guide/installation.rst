Installation
============

PALSpal can be downloaded through pip, Anaconda, or GitHub. It is developed to be OS-agnostic and has been tested and validated on Windows 11, Ubuntu 24, and MacOS (Intel and ARM).

To check if Python is already installed, open the "Terminal" (Windows, Mac, and Linux) or "Command prompt" (Windows) program and run the command

.. code:: shell-session

   python --version

Python is installed if the output says something like

.. code:: shell-session

   Python 3.9.X

If an error occurs after running the above command, try

.. code:: shell-session

   python3 --version

instead. If an error occurs here, Python must be installed. Python can be installed from `www.python.org/downloads <https://www.python.org/downloads/>`__, or if you prefer to use Anaconda (see below), from `www.anaconda.com/download <https://www.anaconda.com/download>`__.

**NOTE: Currently pip and Anaconda are not yet supported for installing PALSpal, please download using the GitHub method (instructions below)**

PIP
---

The easiest method to get started with PALSpal is by downloading from PyPi, using pip. As long as Python 3 is available on your system, you should be able to download PALSpal by opening up a "Terminal" or "Command prompt" and running

.. code:: shell-session

   pip install not-yet-available

To check that it was successfully installed, in the terminal you should be able to run

.. code:: shell-session

   python -c "import palspal; print(palspal.__version__)"

which will return the version of PALSpal that was installed.

Anaconda
--------

PALSpal is available in the Conda-Forge Anaconda channel. Once an Anaconda installer is downloaded to the system (e.g., Anaconda, Miniconda, or Miniforge), PALSpal can be installed with:

.. code:: shell-session

   conda install conda-forge::not-yet-available

GitHub
------

The source code for PALSpal is available on GitHub. Installation from GitHub can be done from the terminal as:

.. code:: shell-session

   pip install git+https://github.com/SmithLabMIT/palspal

This is helpful if there are new updates to PALSpal that have not yet been incorporated into the stable version on PyPI and Conda-Forge. Additionally, users can asks questions, report bugs, and contribute to the development of PALSpal on the GitHub page.

To download the source code from GitHub and install it locally in editable mode, installation can be done as follows:

.. code:: shell-session

   git clone https://github.com/SmithLabMIT/palspal
   cd palspal
   pip install . -e ".[dev,docs]"

where the ``-e`` flag allows for editable mode, and the ``.[dev,docs]`` allows for installation of the development and documentation dependencies. This is useful if you want to contribute to the development of palspal or build the documentation locally.