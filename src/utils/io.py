"""Ввод/вывод: конфиги, пути, хеш конфигурации, json/yaml."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]


def resolve(path: str | Path, root: Path | None = None) -> Path:
    """Относительные пути считаются от корня проекта (или от `root`)."""
    p = Path(path)
    return p if p.is_absolute() else (root or ROOT) / p


def load_yaml(path: str | Path) -> dict:
    with open(resolve(path), encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_yaml(obj: Any, path: str | Path) -> None:
    p = resolve(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(obj, f, allow_unicode=True, sort_keys=False)


def _json_default(o: Any):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    if isinstance(o, set):
        return sorted(o)
    return str(o)


def config_hash(obj: Any, n: int = 8) -> str:
    """Короткий детерминированный хеш конфигурации (для имён кэшей и чекпоинтов)."""
    s = json.dumps(obj, sort_keys=True, default=_json_default)
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:n]


def save_json(obj: Any, path: str | Path) -> None:
    p = resolve(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=_json_default)


def load_json(path: str | Path) -> Any:
    with open(resolve(path), encoding="utf-8") as f:
        return json.load(f)


def ensure_dir(path: str | Path) -> Path:
    p = resolve(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def path_of(cfg: dict, key: str) -> Path:
    """Путь из data.yaml (`paths.<key>`). Корень можно переопределить через cfg['_root'] (тесты)."""
    root = Path(cfg["_root"]) if "_root" in cfg else None
    return resolve(cfg["paths"][key], root)
