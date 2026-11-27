#!/usr/bin/env python3
"""
sanitize_modskin.py — Công cụ tạo gói ModSkin An Toàn cho Liên Quân Mobile (AOV).

Mục tiêu:
  1. Giải nén gói .zip ModSkin bất kỳ (bao gồm skin 3S / Hợp tác).
  2. Tự động phát hiện và loại bỏ các file kịch bản logic chiêu thức AGE Action
     (ages/.../*.xml, prefab_characters/.../skill/*.xml, *_SkillHud_Cutin*, ...),
     vốn là nguyên nhân chính gây lệch tick Lockstep ("trận ảo").
  3. Chỉ giữ lại tài nguyên hiển thị/âm thanh thuần túy (model, texture, audio,
     lính, nút, nền sảnh) và đóng gói lại thành file .zip sạch an toàn.
  4. Hỗ trợ lọc danh mục data.json (bật chế độ an toàn excludedSkins để tránh
     chọn nhầm các skin 3S/Collab dễ lệch tick khi Unlock Skin).
"""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path
from typing import Iterable

# Các pattern đường dẫn bên trong gói ModSkin chứa kịch bản logic AGE Action XML / bytes
UNSAFE_AGE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(^|/)ages?/", re.IGNORECASE),
    re.compile(r"(^|/)prefab_characters/prefab_hero/[^/]+/skill/.*\.(xml|bytes)$", re.IGNORECASE),
    re.compile(r"/skill/[^/]*\.xml$", re.IGNORECASE),
    re.compile(r"(^|/)action/.*\.(xml|bytes)$", re.IGNORECASE),
    re.compile(r"skillhud_cutin", re.IGNORECASE),
)


def is_unsafe_age_entry(member_path: str) -> bool:
    """Return True if archive entry modifies AGE action/skill XML logic."""
    norm = member_path.replace("\\", "/").lstrip("/")
    if not norm or norm.endswith("/"):
        return False
    return any(pat.search(norm) for pat in UNSAFE_AGE_PATTERNS)


def sanitize_modskin_zip(src_zip: Path, dst_zip: Path) -> dict[str, object]:
    """Copy a ModSkin .zip while stripping all AGE Action XML/logic entries."""
    kept: list[str] = []
    removed: list[str] = []

    dst_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src_zip, "r") as zin, zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.is_dir():
                continue
            if is_unsafe_age_entry(info.filename):
                removed.append(info.filename)
                continue
            data = zin.read(info.filename)
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, data)
            kept.append(info.filename)

    return {
        "source": str(src_zip),
        "output": str(dst_zip),
        "kept_count": len(kept),
        "removed_count": len(removed),
        "removed_entries": removed,
    }


def sanitize_catalog_json(
    catalog: dict,
    extra_excluded: dict[str, Iterable[int]] | None = None,
    safe_mode_note: str = "Chế độ an toàn (đã bật excludedSkins chống trận ảo)",
) -> dict:
    """Ensure data.json preserves excludedSkins and merges optional extra exclusions."""
    cleaned = json.loads(json.dumps(catalog))
    excluded = cleaned.setdefault("excludedSkins", {})
    if extra_excluded:
        for hero_id, skin_ids in extra_excluded.items():
            cur = set(int(x) for x in excluded.get(str(hero_id), []))
            cur.update(int(x) for x in skin_ids)
            excluded[str(hero_id)] = sorted(cur)
    cleaned["_ktaov_meta"] = {
        "safe_mode": True,
        "note": safe_mode_note,
    }
    return cleaned


def main() -> int:
    parser = argparse.ArgumentParser(description="Sanitize AOV ModSkin .zip packs by removing AGE Action XML files.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_zip = sub.add_parser("zip", help="Strip AGE Action XML files from a ModSkin .zip pack")
    p_zip.add_argument("--in", dest="src", required=True, type=Path, help="Input ModSkin .zip")
    p_zip.add_argument("--out", dest="dst", required=True, type=Path, help="Output clean .zip")

    p_cat = sub.add_parser("catalog", help="Validate/sanitize a data.json catalog")
    p_cat.add_argument("--in", dest="src", required=True, type=Path, help="Input data.json")
    p_cat.add_argument("--out", dest="dst", required=True, type=Path, help="Output clean data.json")

    args = parser.parse_args()
    if args.cmd == "zip":
        report = sanitize_modskin_zip(args.src, args.dst)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.cmd == "catalog":
        raw = json.loads(args.src.read_text(encoding="utf-8"))
        out = sanitize_catalog_json(raw)
        args.dst.parent.mkdir(parents=True, exist_ok=True)
        args.dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Sanitized catalog written to {args.dst} (excludedSkins={len(out.get('excludedSkins', {}))})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
