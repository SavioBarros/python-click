import os

import pytest

import click.utils


@pytest.mark.parametrize("roaming, key", [(True, "APPDATA"), (False, "LOCALAPPDATA")])
def test_get_app_dir_windows(monkeypatch, tmp_path, roaming, key):
    monkeypatch.setattr(click.utils, "WIN", True)
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    expected = os.path.join(os.environ[key], "Foo Bar")
    assert click.get_app_dir("Foo Bar", roaming=roaming) == expected


@pytest.mark.parametrize("roaming, key", [(True, "APPDATA"), (False, "LOCALAPPDATA")])
def test_get_app_dir_windows_fallback(monkeypatch, roaming, key):
    monkeypatch.setattr(click.utils, "WIN", True)
    monkeypatch.delenv(key, raising=False)
    assert click.get_app_dir("Foo Bar", roaming=roaming) == os.path.join(
        os.path.expanduser("~"), "Foo Bar"
    )


@pytest.mark.parametrize(
    "platform, force_posix, xdg, relative",
    [
        ("darwin", False, False, ("Library", "Application Support", "Foo Bar")),
        ("darwin", True, False, (".foo-bar",)),
        ("linux", True, True, (".foo-bar",)),
        ("linux", False, True, ("xdg", "foo-bar")),
        ("linux", False, False, (".config", "foo-bar")),
    ],
)
def test_get_app_dir_posix(monkeypatch, tmp_path, platform, force_posix, xdg, relative):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    if xdg:
        monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    else:
        monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    # Restore the simulated platform before pytest resumes its own work.
    with monkeypatch.context() as m:
        m.setattr(click.utils, "WIN", False)
        m.setattr(click.utils.sys, "platform", platform)
        actual = click.get_app_dir("Foo Bar", force_posix=force_posix)
    assert os.path.normpath(actual) == os.path.normpath(os.path.join(str(tmp_path), *relative))

