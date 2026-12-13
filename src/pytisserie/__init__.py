"""pytisserie: a data set management layer."""

# Standard Library
from importlib.metadata import version as _distribution_version

__all__ = ["__version__"]

__version__ = _distribution_version("pytisserie")
