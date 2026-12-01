"""Tools for using GIT in python, based on gitpython."""

from .gittools import DirtyRepo, NotInTree
from .gittools import current_commit_hash, path_status, module_status
from .gittools import repo_tags, path_in_tree
from .gittools import check_modules, generate_metadata, save_metadata

from importlib.metadata import version   # stdlib since Python 3.8

__author__ = 'Olivier Vincent'
__version__ = version('gittools')
__license__ = '3-Clause BSD'

__all__ = [
    # exceptions
    "DirtyRepo", "NotInTree",
    # path / repo functions
    "current_commit_hash", "path_status", "repo_tags", "path_in_tree",
    # module functions
    "module_status", "check_modules",
    # metadata
    "generate_metadata", "save_metadata",
]