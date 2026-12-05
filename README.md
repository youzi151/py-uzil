# uzilpy

Small Python utilities (`src/uzilpy`). They are independent building blocks, not an application runtime.

Requires Python 3.11+. MIT licensed.

## Install

```bash
uv sync
```

## Modules

| Import | Role |
|--------|------|
| `uzilpy.BufferStreamer` | Async chunked binary send (`stream_data` / `stream_bdict`) |
| `uzilpy.invoker` | Frame-capped callback loop, delayed tasks, signals |
| `uzilpy.config` | `use`/`get` merged `.uzcfg` dir; `load`/`save` single file |
| `uzilpy.utq` | Tag query (`UTQ`): store `scope:val` tags on named targets, then `query` / `search` |

`IDPool` backs `BufferStreamer` and is not re-exported.

```python
from uzilpy import BufferStreamer, invoker, config, utq
```

## Example (config)

```python
from uzilpy import config

config.root_dir = "./my_config"
merged = config.use(cache_key="app")
cached = config.get("app")  # None until use(); no disk read
config.save({"debug": True}, file_path="./my_config/100._runtime.uzcfg")
```

## Example (UTQ)

```python
from uzilpy.utq import UTQ

inst = UTQ().once()
inst.set_data("Aman", ["role:dps", "gender:male"])
inst.set_data("Cman", ["role:sup", "gender:male"])
inst.search("-role:dps gender:male")  # {"Cman": True}
```

## Tests

```bash
uv run pytest
```
