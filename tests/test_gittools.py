"""Tests for the gittools module (pytest)."""

import json

import pytest

import gittools
from pathlib import Path


basepath = Path(gittools.__file__).parent / '..'


def test_cch():
    """Test current_commit_hash()"""
    cch = gittools.current_commit_hash(checkdirty=False)
    assert type(cch) is str


def test_pst():
    """Test path_status()"""
    pst = gittools.path_status()
    assert type(pst['hash']) is str
    assert pst['status'] in ('clean', 'dirty')


def test_mst():
    """Test module_status()"""
    mst = gittools.module_status(gittools, nogit_ok=True)
    assert type(mst['status']) is str


def test_chmd():
    """Test check_modules"""
    info = gittools.check_modules(
        (gittools,),
        dirty_ok=True,
        dirty_warning=True,
        notag_warning=True,
        nogit_ok=True,
        nogit_warning=True,
    )
    assert type(info['gittools']['status']) is str


def test_gmd():
    """Test generate_metadata(): returns dict with info, time (utc), module info."""
    if not hasattr(gittools, 'generate_metadata'):
        pytest.skip('generate_metadata not in this gittools version')
    md = gittools.generate_metadata(
        info={'test': 'test', 'other': 33},
        modules=(gittools,),
        nogit_ok=True,
        dirty_ok=True,
    )
    assert md['test'] == 'test' and md['other'] == 33
    assert isinstance(md['time (utc)'], str)
    assert isinstance(md['code version']['gittools']['status'], str)
    # without modules: no 'code version' key
    md2 = gittools.generate_metadata(info={'a': 1})
    assert 'code version' not in md2 and md2['a'] == 1


def test_smd(tmp_path):
    """Test save_metadata(): writes a json file with info + time + module info."""
    param = {'test': 'test', 'other': 33}
    file = tmp_path / 'metadata_file_test.json'
    gittools.save_metadata(
        file,
        info=param,
        modules=(gittools,),
        nogit_ok=True,
        nogit_warning=True,
        dirty_ok=True,
        dirty_warning=True,
        notag_warning=True,
    )
    assert file.exists()
    md = json.loads(file.read_text())
    assert md['test'] == 'test' and md['other'] == 33
    assert 'time (utc)' in md and 'code version' in md


def test_smd_module_deprecated(tmp_path):
    """The old module= argument still works but warns (DeprecationWarning)."""
    file = tmp_path / 'md.json'
    with pytest.warns(DeprecationWarning):
        gittools.save_metadata(file, module=gittools, nogit_ok=True, dirty_ok=True)
    assert file.exists()


def test_tags():
    """Test repo_tags()"""
    tags = gittools.repo_tags()
    assert len(tags) > 0


def test_path_in_tree():
    """path_in_tree(): repo root is in tree; an untracked file inside the repo is not."""
    import git
    from gittools import path_in_tree
    commit = git.Repo(basepath, search_parent_directories=True).head.commit
    assert path_in_tree(basepath, commit) is True
    untracked = basepath / 'untracked_xyz123.txt'
    untracked.write_text('x')
    try:
        assert path_in_tree(untracked, commit) is False
    finally:
        untracked.unlink()


def test_not_in_tree_exception():
    """current_commit_hash(checktree=True) raises NotInTree for a file inside the
    repo but not tracked in the current commit."""
    untracked = basepath / 'untracked_xyz123.txt'
    untracked.write_text('x')
    try:
        with pytest.raises(gittools.NotInTree):
            gittools.current_commit_hash(untracked, checkdirty=False, checktree=True)
    finally:
        untracked.unlink()


def test_make_iterable():
    """_make_iterable: non-iterables -> 1-tuple, iterables unchanged."""
    from gittools.gittools import _make_iterable, is_iterable
    assert _make_iterable(5) == (5,)
    assert _make_iterable([1, 2]) == [1, 2]
    assert is_iterable('ab') and not is_iterable(3)