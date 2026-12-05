import os
import re
import tomllib

import tomli_w
from overdict import merge

_key_to_inst: dict[tuple[str, str], dict] = {}

root_dir = "."
RUNTIME_FILENAME = "100._runtime.uzcfg"
_UZCFG_SUFFIX = ".uzcfg"
_NSRE = re.compile(r"(\d+)")


def _effective_cfg_dir(cfg_dir: str | None) -> str:
    return cfg_dir if cfg_dir is not None else root_dir


def _natural_sort_key(name: str) -> list:
    return [int(text) if text.isdigit() else text.lower() for text in _NSRE.split(name)]


def _discover_uzcfg_files(cfg_dir: str | None) -> list[str]:
    directory = _effective_cfg_dir(cfg_dir)
    if not os.path.isdir(directory):
        return []
    names = [n for n in os.listdir(directory) if n.endswith(_UZCFG_SUFFIX)]
    names.sort(key=_natural_sort_key)
    return [os.path.join(directory, n) for n in names]


def _load_uzcfg(path: str) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def _save_uzcfg(path: str, data: dict) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        tomli_w.dump(data, f)


def _default_runtime_path() -> str:
    return os.path.join(root_dir, RUNTIME_FILENAME)


def _load_merged(cfg_dir: str | None, files: list[str] | None) -> dict:
    if files is None:
        files = _discover_uzcfg_files(cfg_dir)

    layers: list[dict] = []
    for path in files:
        if os.path.exists(path):
            layers.append(_load_uzcfg(path))

    if not layers:
        return {}
    return merge(*layers)


def use(
    cfg_dir: str | None = None,
    files: list[str] | None = None,
    *,
    cache_key: str = "default",
) -> dict:
    """
    從目錄合併載入設定並寫入快取（每次都讀碟）。
    :param cfg_dir: 設定目錄；省略時使用 root_dir
    :param files: 設定檔路徑；省略時自動載入 effective dir 內所有 .uzcfg
    :param cache_key: 快取識別（非檔名）
    :return: 合併後的設定字典
    """
    directory = _effective_cfg_dir(cfg_dir)
    cfg = _load_merged(cfg_dir, files)
    _key_to_inst[(cache_key, directory)] = cfg
    return cfg


def get(cache_key: str = "default", cfg_dir: str | None = None) -> dict | None:
    """
    僅從快取讀取先前 use() 合併的設定；不讀碟。
    :param cache_key: 快取識別（須與 use 時相同）
    :param cfg_dir: 設定目錄；省略時使用 root_dir（須與 use 時相同）
    :return: 設定字典，若尚未 use 則 None
    """
    directory = _effective_cfg_dir(cfg_dir)
    return _key_to_inst.get((cache_key, directory))


def save(file_path: str | None = None, cfg_dict: dict | None = None) -> None:
    """
    儲存單一設定檔（不影響 use/get 快取）。
    :param file_path: .uzcfg 完整路徑；省略時為 {root_dir}/100._runtime.uzcfg
    :param cfg_dict: 設定字典
    """
    if cfg_dict is None:
        cfg_dict = {}
    if file_path is None:
        file_path = _default_runtime_path()
    _save_uzcfg(file_path, cfg_dict)


def load(file_path: str | None = None) -> dict:
    """
    載入單一設定檔（不影響 use/get 快取）。
    :param file_path: .uzcfg 完整路徑；省略時為 {root_dir}/100._runtime.uzcfg
    :return: 設定字典；檔案不存在則 {}
    """
    if file_path is None:
        file_path = _default_runtime_path()
    if os.path.exists(file_path):
        return _load_uzcfg(file_path)
    return {}


def merge_dict(dict_a: dict, dict_b: dict) -> dict:
    """
    合併兩個字典（語意同 overdict.merge）
    :param dict_a: 主要字典
    :param dict_b: 覆蓋字典
    :return: 合併後的字典
    """
    return merge(dict_a, dict_b)