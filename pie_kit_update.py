#!/usr/bin/env python3
"""PIE Research Kit OTA 更新工具（只用 Python 3 標準函式庫）。

用法：
  python3 pie_kit_update.py --check [--source <資料夾或網址>]
  python3 pie_kit_update.py [--source <資料夾或網址>] [--allow-downgrade]
  python3 pie_kit_update.py --rollback
  python3 pie_kit_update.py --build-manifest [--version X.Y.Z] [--released-at YYYY-MM-DD]
                                             [--summary "本次異動摘要"]

受管範圍：只有 kit/ 底下的檔案與根目錄的 manifest.json 會被更新。
local/ 永遠不會被讀寫、覆蓋或刪除。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.json"
KIT_DIR = ROOT / "kit"
BACKUP_DIR = ROOT / ".backup"
MANAGED_PREFIX = "kit/"
TIMEOUT = 30

KIT_NAME = "PIE Research Kit"
DEFAULT_REPO_BASE_URL = "https://raw.githubusercontent.com/peianalyst-dot/pie-research-kit/main"


class OTAError(Exception):
    pass


# ---------------------------------------------------------------- helpers
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise OTAError(f"找不到 {path.name}")
    except json.JSONDecodeError as e:
        raise OTAError(f"{path} 不是有效的 JSON：{e}")


def write_json_atomic(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def parse_version(v: str) -> tuple:
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:[-+].*)?", str(v).strip())
    if not m:
        raise OTAError(f"無法解析版本號：{v!r}")
    return tuple(int(x) for x in m.groups())


def safe_managed_path(rel: str) -> Path:
    """只允許 kit/ 底下的相對路徑；拒絕 ..、絕對路徑、反斜線、符號連結跳脫。"""
    if not isinstance(rel, str) or not rel:
        raise OTAError(f"不合法的檔案路徑：{rel!r}")
    if "\\" in rel or "\x00" in rel or ".." in rel or "%" in rel:
        raise OTAError(f"拒絕不安全的路徑：{rel!r}")
    if not rel.startswith(MANAGED_PREFIX):
        raise OTAError(f"拒絕非受管路徑（必須以 kit/ 開頭）：{rel!r}")
    pp = PurePosixPath(rel)
    if pp.is_absolute() or any(part in ("..", "", ".") for part in rel.split("/")):
        raise OTAError(f"拒絕路徑跳脫：{rel!r}")
    target = ROOT / pp
    # 逐層檢查符號連結
    cur = ROOT
    for part in pp.parts:
        cur = cur / part
        if cur.is_symlink():
            raise OTAError(f"拒絕符號連結路徑：{rel!r}")
    resolved_kit = KIT_DIR.resolve()
    if resolved_kit not in target.resolve().parents:
        raise OTAError(f"路徑超出 kit/：{rel!r}")
    return target


def validate_manifest(m: dict, label: str) -> dict:
    if not isinstance(m, dict):
        raise OTAError(f"{label} manifest 格式錯誤")
    for key in ("version", "files"):
        if key not in m:
            raise OTAError(f"{label} manifest 缺少欄位 {key}")
    parse_version(m["version"])
    if not isinstance(m["files"], dict):
        raise OTAError(f"{label} manifest 的 files 必須是物件")
    for rel, meta in m["files"].items():
        safe_managed_path(rel)
        if not isinstance(meta, dict) or not re.fullmatch(r"[0-9a-f]{64}", str(meta.get("sha256", ""))):
            raise OTAError(f"{label} manifest 中 {rel} 的 sha256 不合法")
    return m


# ---------------------------------------------------------------- source
def is_url(source: str) -> bool:
    return urllib.parse.urlparse(source).scheme in ("http", "https")


def fetch(source: str, rel: str) -> bytes:
    if is_url(source):
        url = source.rstrip("/") + "/" + urllib.parse.quote(rel)
        req = urllib.request.Request(url, headers={"User-Agent": "pie-kit-update/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        except Exception as e:  # noqa: BLE001
            raise OTAError(f"下載失敗 {url}：{e}")
    base = Path(source).expanduser().resolve()
    if not base.is_dir():
        raise OTAError(f"來源資料夾不存在：{source}")
    p = (base / rel).resolve()
    if base not in p.parents:
        raise OTAError(f"來源路徑跳脫：{rel}")
    try:
        return p.read_bytes()
    except FileNotFoundError:
        raise OTAError(f"來源缺少檔案：{p}")


def resolve_source(arg: str | None, local_manifest: dict) -> str:
    source = arg or local_manifest.get("repo_base_url") or ""
    if not source:
        raise OTAError("沒有更新來源；請用 --source 指定，或在 manifest.json 設定 repo_base_url")
    if not is_url(source) and "://" in source:
        raise OTAError(f"不支援的來源協定：{source}")
    if "<" in source or ">" in source:
        raise OTAError(
            "更新來源仍含未替換的佔位字串（含 < 或 >），"
            "上架前請換成正式載點；測試時可用 --source <資料夾或網址>"
        )
    return source


def fetch_remote_manifest(source: str) -> dict:
    raw = fetch(source, "manifest.json")
    try:
        m = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise OTAError(f"遠端 manifest.json 解析失敗：{e}")
    return validate_manifest(m, "遠端")


def local_kit_files() -> dict:
    out = {}
    if KIT_DIR.is_dir():
        for p in sorted(KIT_DIR.rglob("*")):
            if p.is_file() and not p.is_symlink():
                out[p.relative_to(ROOT).as_posix()] = p
    return out


# ---------------------------------------------------------------- commands
def cmd_build_manifest(args) -> int:
    m = {}
    if MANIFEST.exists():
        m = load_json(MANIFEST)
    m["kit_name"] = m.get("kit_name", KIT_NAME)
    m["version"] = args.version or m.get("version", "1.0.0")
    parse_version(m["version"])
    m["released_at"] = args.released_at or m.get("released_at", datetime.now().strftime("%Y-%m-%d"))
    m["repo_base_url"] = m.get("repo_base_url", DEFAULT_REPO_BASE_URL)
    if args.summary is not None:
        m["changelog_summary"] = args.summary
    m.setdefault("changelog_summary", "")
    files = {}
    for rel, p in local_kit_files().items():
        safe_managed_path(rel)
        files[rel] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
    m["files"] = files
    ordered = {k: m[k] for k in ("kit_name", "version", "released_at", "repo_base_url", "changelog_summary", "files")}
    ordered.update({k: v for k, v in m.items() if k not in ordered})
    write_json_atomic(MANIFEST, ordered)
    print(f"已重建 manifest.json：版本 {ordered['version']}，kit/ 共 {len(files)} 個檔案")
    for rel, meta in files.items():
        print(f"  {meta['sha256'][:12]}  {meta['bytes']:>7}  {rel}")
    return 0


def diff_against_remote(remote: dict):
    disk = local_kit_files()
    changed, added, removed, same = [], [], [], []
    for rel, meta in sorted(remote["files"].items()):
        p = safe_managed_path(rel)
        if rel not in disk:
            added.append(rel)
        elif sha256_file(p) != meta["sha256"]:
            changed.append(rel)
        else:
            same.append(rel)
    for rel in sorted(disk):
        if rel not in remote["files"]:
            removed.append(rel)
    return changed, added, removed, same


def cmd_check(args) -> int:
    local = validate_manifest(load_json(MANIFEST), "本機")
    source = resolve_source(args.source, local)
    remote = fetch_remote_manifest(source)
    changed, added, removed, same = diff_against_remote(remote)
    lv, rv = parse_version(local["version"]), parse_version(remote["version"])
    print(f"本機版本：{local['version']}")
    print(f"遠端版本：{remote['version']}（{remote.get('released_at', '日期未標示')}）")
    if rv > lv:
        print("狀態：有新版本可更新 → python3 pie_kit_update.py")
    elif rv < lv:
        print("狀態：本機版本比來源新")
    elif changed or added or removed:
        print("狀態：版本相同，但 kit/ 內容與來源不一致（本機可能被修改或檔案不完整）")
    else:
        print("狀態：已是最新，kit/ 內容一致")
    for label, items in (("將更新", changed), ("將新增", added), ("將移除", removed)):
        for rel in items:
            print(f"  {label}：{rel}")
    if remote.get("changelog_summary"):
        print(f"本次異動摘要：{remote['changelog_summary']}")
    return 0 if (rv <= lv and not (changed or added or removed)) else 10


def new_backup() -> Path:
    ts = datetime.now(timezone.utc).astimezone().strftime("%Y%m%d-%H%M%S-%f")
    b = BACKUP_DIR / ts
    b.mkdir(parents=True, exist_ok=False)
    return b


def restore_backup(b: Path) -> None:
    info_path = b / "_backup.json"
    info = load_json(info_path) if info_path.exists() else {}
    for rel in info.get("added", []):
        p = safe_managed_path(rel)
        if p.exists():
            p.unlink()
    bkit = b / "kit"
    if bkit.is_dir():
        for p in sorted(bkit.rglob("*")):
            if p.is_file():
                rel = p.relative_to(b).as_posix()
                dest = safe_managed_path(rel)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest)
    if (b / "manifest.json").exists():
        shutil.copy2(b / "manifest.json", MANIFEST)
    # 清掉還原後留下的空資料夾（只在 kit/ 內）
    if KIT_DIR.is_dir():
        for d in sorted((d for d in KIT_DIR.rglob("*") if d.is_dir()), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()


def cmd_update(args) -> int:
    local = validate_manifest(load_json(MANIFEST), "本機")
    source = resolve_source(args.source, local)
    remote = fetch_remote_manifest(source)
    lv, rv = parse_version(local["version"]), parse_version(remote["version"])
    if rv < lv and not args.allow_downgrade:
        print(f"來源版本 {remote['version']} 比本機 {local['version']} 舊；若確定要降版請加 --allow-downgrade")
        return 3

    changed, added, removed, same = diff_against_remote(remote)
    if not (changed or added or removed) and local["version"] == remote["version"] \
            and local.get("files") == remote.get("files"):
        print(f"已是最新版本 {local['version']}，不需要更新。（local/ 未變動）")
        return 0

    # 1) 先下載所有要更新／新增的檔案到暫存區，全部驗過 SHA-256 才動任何檔案
    staged = {}
    with tempfile.TemporaryDirectory(prefix="pie-kit-stage-") as td:
        stage = Path(td)
        for rel in changed + added:
            data = fetch(source, rel)
            meta = remote["files"][rel]
            got = sha256_bytes(data)
            if got != meta["sha256"]:
                raise OTAError(
                    f"SHA-256 不符，已中止更新，未變更任何檔案：{rel}\n"
                    f"  預期 {meta['sha256']}\n  實際 {got}"
                )
            if "bytes" in meta and int(meta["bytes"]) != len(data):
                raise OTAError(f"檔案大小不符，已中止更新，未變更任何檔案：{rel}")
            sp = stage / rel
            sp.parent.mkdir(parents=True, exist_ok=True)
            sp.write_bytes(data)
            staged[rel] = data

        # 2) 備份目前的 kit/ 與 manifest.json
        backup = new_backup()
        if KIT_DIR.is_dir():
            shutil.copytree(KIT_DIR, backup / "kit", symlinks=False)
        shutil.copy2(MANIFEST, backup / "manifest.json")
        write_json_atomic(backup / "_backup.json", {
            "from_version": local["version"],
            "to_version": remote["version"],
            "added": added,
            "changed": changed,
            "removed": removed,
        })

        # 3) 替換（任何錯誤就自動還原）
        try:
            for rel, data in staged.items():
                dest = safe_managed_path(rel)
                dest.parent.mkdir(parents=True, exist_ok=True)
                tmp = dest.with_name(dest.name + ".ota-tmp")
                tmp.write_bytes(data)
                tmp.replace(dest)
            for rel in removed:
                safe_managed_path(rel).unlink()
            # 移除檔案後，清掉 kit/ 內留下的空資料夾（不影響 kit/ 本身）
            if removed and KIT_DIR.is_dir():
                for d in sorted((d for d in KIT_DIR.rglob("*") if d.is_dir()), reverse=True):
                    if not any(d.iterdir()):
                        d.rmdir()
            write_json_atomic(MANIFEST, remote)
            # 4) 最後再驗一次落地結果
            for rel, meta in remote["files"].items():
                p = safe_managed_path(rel)
                if not p.is_file() or sha256_file(p) != meta["sha256"]:
                    raise OTAError(f"更新後校驗失敗：{rel}")
        except Exception:
            restore_backup(backup)
            raise

    print(f"更新完成：{local['version']} → {remote['version']}")
    for label, items in (("更新", changed), ("新增", added), ("移除", removed)):
        for rel in items:
            print(f"  {label}：{rel}")
    print(f"  未變動：{len(same)} 個檔案")
    if remote.get("changelog_summary"):
        print(f"本次異動摘要：{remote['changelog_summary']}")
    print(f"備份：{backup.relative_to(ROOT).as_posix()}/（可用 --rollback 還原）")
    print("local/ 未被更新程序觸碰。")
    return 0


def list_backups() -> list:
    if not BACKUP_DIR.is_dir():
        return []
    return sorted(d for d in BACKUP_DIR.iterdir() if d.is_dir() and (d / "manifest.json").exists())


def cmd_rollback(args) -> int:
    backups = list_backups()
    if not backups:
        raise OTAError("沒有可還原的備份（.backup/ 是空的）")
    b = backups[-1]
    before = load_json(MANIFEST).get("version", "?") if MANIFEST.exists() else "?"
    restore_backup(b)
    after = load_json(MANIFEST).get("version", "?")
    used = BACKUP_DIR / "_restored"
    used.mkdir(exist_ok=True)
    shutil.move(str(b), str(used / b.name))
    print(f"已還原備份 {b.name}：版本 {before} → {after}")
    print("local/ 未被還原程序觸碰。")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="PIE Research Kit OTA 更新工具（只用 Python 標準函式庫）")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="只檢查是否有新版本，不變更檔案")
    g.add_argument("--rollback", action="store_true", help="還原最近一次更新前的備份")
    g.add_argument("--build-manifest", action="store_true", help="維護者用：重算 kit/ 的 SHA-256 並更新 manifest.json")
    ap.add_argument("--source", help="更新來源：本機資料夾或 http(s) 網址（預設用 manifest.json 的 repo_base_url）")
    ap.add_argument("--allow-downgrade", action="store_true", help="允許更新到比本機舊的版本")
    ap.add_argument("--version", help="--build-manifest 時設定版本號")
    ap.add_argument("--released-at", help="--build-manifest 時設定發佈日期 YYYY-MM-DD")
    ap.add_argument("--summary", help="--build-manifest 時設定本次異動摘要")
    args = ap.parse_args(argv)
    try:
        if args.build_manifest:
            return cmd_build_manifest(args)
        if args.rollback:
            return cmd_rollback(args)
        if args.check:
            return cmd_check(args)
        return cmd_update(args)
    except OTAError as e:
        print(f"錯誤：{e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
