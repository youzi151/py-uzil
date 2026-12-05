import pytest

from uzilpy import config


@pytest.fixture(autouse=True)
def reset_config_state():
    config._key_to_inst.clear()
    config.root_dir = "."
    yield
    config._key_to_inst.clear()
    config.root_dir = "."


def _write_uzcfg(path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def test_natural_sort_merge_order(tmp_path):
    config.root_dir = str(tmp_path)
    _write_uzcfg(tmp_path / "20-b.uzcfg", 'x = "from_b"\n')
    _write_uzcfg(tmp_path / "3-a.uzcfg", 'x = "from_a"\n')

    cfg = config.use()

    assert cfg["x"] == "from_b"


def test_overdict_nested_merge(tmp_path):
    config.root_dir = str(tmp_path)
    _write_uzcfg(
        tmp_path / "10-base.uzcfg",
        """
[section]
a = 1
b = 1
""",
    )
    _write_uzcfg(
        tmp_path / "20-overlay.uzcfg",
        """
[section]
b = 2
""",
    )

    cfg = config.use()

    assert cfg["section"]["a"] == 1
    assert cfg["section"]["b"] == 2


def test_cfg_dir_overrides_root_dir(tmp_path):
    main = tmp_path / "main"
    alt = tmp_path / "alt"
    main.mkdir()
    alt.mkdir()
    config.root_dir = str(main)
    _write_uzcfg(main / "01-main.uzcfg", 'source = "main"\n')
    _write_uzcfg(alt / "01-alt.uzcfg", 'source = "alt"\n')

    cfg = config.use(cfg_dir=str(alt))

    assert cfg["source"] == "alt"


def test_save_load_default_runtime_path(tmp_path):
    config.root_dir = str(tmp_path)
    data = {"answer": 42, "nested": {"ok": True}}
    config.save(cfg_dict=data)
    runtime = tmp_path / config.RUNTIME_FILENAME
    assert runtime.is_file()
    assert config.load() == data


def test_save_load_explicit_file_path(tmp_path):
    alt = tmp_path / "cfg"
    alt.mkdir()
    config.root_dir = str(tmp_path)
    runtime = alt / config.RUNTIME_FILENAME
    data = {"k": "v"}
    config.save(cfg_dict=data, file_path=str(runtime))
    assert config.load(file_path=str(runtime)) == data
    assert not (tmp_path / config.RUNTIME_FILENAME).exists()


def test_get_returns_none_before_use(tmp_path):
    config.root_dir = str(tmp_path)
    assert config.get("x") is None


def test_get_after_use(tmp_path):
    config.root_dir = str(tmp_path)
    _write_uzcfg(tmp_path / "01.uzcfg", 'v = 1\n')
    config.use(cache_key="x")
    assert config.get("x") == {"v": 1}


def test_get_does_not_read_disk(tmp_path):
    config.root_dir = str(tmp_path)
    uz = tmp_path / "01.uzcfg"
    _write_uzcfg(uz, 'v = 1\n')
    config.use(cache_key="x")
    uz.unlink()
    assert config.get("x") == {"v": 1}
    assert config.use(cache_key="x") == {}


def test_use_refreshes_cache(tmp_path):
    config.root_dir = str(tmp_path)
    uz = tmp_path / "01.uzcfg"
    _write_uzcfg(uz, 'v = 1\n')
    config.use(cache_key="x")
    _write_uzcfg(uz, 'v = 2\n')
    config.use(cache_key="x")
    assert config.get("x") == {"v": 2}


def test_cache_keyed_by_directory(tmp_path):
    a = tmp_path / "a"
    b = tmp_path / "b"
    a.mkdir()
    b.mkdir()
    _write_uzcfg(a / "01.uzcfg", 'v = 1\n')
    _write_uzcfg(b / "01.uzcfg", 'v = 2\n')

    config.use(cache_key="shared", cfg_dir=str(a))
    config.use(cache_key="shared", cfg_dir=str(b))

    assert config.get("shared", cfg_dir=str(a)) == {"v": 1}
    assert config.get("shared", cfg_dir=str(b)) == {"v": 2}


def test_merge_dict_delegates_to_overdict():
    left = {"a": {"x": 1}, "b": 1}
    right = {"a": {"y": 2}, "b": 2}
    merged = config.merge_dict(left, right)
    assert merged == {"a": {"x": 1, "y": 2}, "b": 2}