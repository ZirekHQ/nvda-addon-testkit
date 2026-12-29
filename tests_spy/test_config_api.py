import xmlrpc.client

import config
import pytest
from nvda_testkit_spy import config_api

from tests_spy.nvda_stubs import FakeSection


@pytest.fixture
def api(event_queue):
    return config_api


def test_get_walks_a_path(api):
    assert api.config_get(["speech", "synth"]) == "espeak"
    assert api.config_get(["speech", "espeak", "rate"]) == 50


def test_get_a_missing_path_raises_with_the_path_in_the_message(api):
    with pytest.raises(KeyError, match=r"speech\.nosuch"):
        api.config_get(["speech", "nosuch"])


def test_get_of_a_section_returns_something_xmlrpc_can_carry(api):
    section = api.config_get(["speech"])
    assert section == {"synth": "espeak", "espeak": {"rate": 50}}
    xmlrpc.client.dumps((section,), allow_none=True)


def test_get_of_the_whole_config_returns_something_xmlrpc_can_carry(api):
    whole = api.config_get([])
    assert whole["braille"]["display"] == "noBraille"
    xmlrpc.client.dumps((whole,), allow_none=True)


def test_set_writes_through(api):
    api.config_set(["speech", "synth"], "oneCore")
    assert config.conf["speech"]["synth"] == "oneCore"


def test_set_creates_intermediate_sections(api):
    api.config_set(["myAddon", "nested", "flag"], True)
    assert config.conf["myAddon"]["nested"]["flag"] is True


def test_set_of_a_leaf_does_not_wipe_the_section_it_walks_through(api):
    api.config_set(["speech", "espeak", "rate"], 60)
    assert config.conf["speech"]["espeak"]["rate"] == 60
    assert config.conf["speech"]["synth"] == "espeak", "walking past a section must not empty it"


def test_snapshot_is_a_plain_dict_xmlrpc_can_carry(api):
    snapshot = api.config_snapshot()
    assert type(snapshot) is dict
    assert type(snapshot["speech"]) is dict
    xmlrpc.client.dumps((snapshot,), allow_none=True)


def test_snapshot_and_restore_round_trip(api):
    snapshot = api.config_snapshot()
    api.config_set(["speech", "synth"], "changed")
    api.config_set(["brand", "new"], 1)
    api.config_restore(snapshot)
    assert config.conf["speech"]["synth"] == "espeak"
    assert config.conf["brand"].dict() == {}


def test_a_snapshot_is_a_deep_copy_not_a_live_view(api):
    snapshot = api.config_snapshot()
    config.conf["speech"]["synth"] = "mutated after the snapshot"
    assert snapshot["speech"]["synth"] == "espeak"


def test_restore_runs_twice_without_error(api):
    """reset() calls it before and after every test; the second must work too."""
    snapshot = api.config_snapshot()
    api.config_restore(snapshot)
    api.config_restore(snapshot)
    assert api.config_snapshot() == snapshot


def test_snapshot_stringifies_a_leaf_xmlrpc_cannot_marshal(api):
    """Real NVDA's config tree holds leaves .dict() alone does not flatten --

    e.g. a config.featureFlag entry comes back as a raw, unresolved
    `property` descriptor rather than its value.
    """

    config.conf["quirky"] = {"flag": property(lambda self: True)}
    snapshot = api.config_snapshot()
    assert isinstance(snapshot["quirky"]["flag"], str)
    xmlrpc.client.dumps((snapshot,), allow_none=True)


class _SectionChangedMidWalk(FakeSection):
    """Adds a sibling key while the tree is walked, as NVDA's console monitor thread does."""

    def __init__(self, changes):
        super().__init__({"kept": True})
        self._changes = iter(range(changes))

    def dict(self):
        change = next(self._changes, None)
        if change is not None:
            config.conf["racy"]._data[f"late{change}"] = change
        return super().dict()


def _install_racy_section(changes):
    config.conf["racy"] = {}
    config.conf["racy"]._data["moving"] = _SectionChangedMidWalk(changes)


def test_snapshot_is_complete_when_the_config_changes_during_the_walk(api):
    _install_racy_section(changes=2)
    snapshot = api.config_snapshot()
    assert snapshot["racy"] == {"moving": {"kept": True}, "late0": 0, "late1": 1}
    assert snapshot["speech"] == {"synth": "espeak", "espeak": {"rate": 50}}


def test_get_of_a_section_survives_a_change_during_the_walk(api):
    _install_racy_section(changes=1)
    assert api.config_get(["racy"]) == {"moving": {"kept": True}, "late0": 0}


def test_restore_survives_a_change_during_the_walk(api):
    snapshot = api.config_snapshot()
    api.config_set(["speech", "synth"], "changed")
    _install_racy_section(changes=1)
    api.config_restore(snapshot)
    assert config.conf["speech"]["synth"] == "espeak"
    assert config.conf["racy"].dict() == {}


def test_snapshot_says_so_when_the_config_never_stops_changing(api):
    _install_racy_section(changes=1000)
    with pytest.raises(RuntimeError, match="configuration kept changing"):
        api.config_snapshot()


def test_snapshot_does_not_retry_an_unrelated_runtime_error(api, monkeypatch):
    calls = []

    def fail():
        calls.append("dict")
        raise RuntimeError("unrelated")

    monkeypatch.setattr(config.conf, "dict", fail)
    with pytest.raises(RuntimeError, match=r"^unrelated$"):
        api.config_snapshot()
    assert calls == ["dict"]
