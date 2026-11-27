import json
import zipfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sanitize_modskin import is_unsafe_age_entry, sanitize_catalog_json, sanitize_modskin_zip


def test_sanitize_modskin_zip_strips_age_xml(tmp_path: Path):
    src = tmp_path / "dirty_3s.zip"
    dst = tmp_path / "clean_3s.zip"
    with zipfile.ZipFile(src, "w") as z:
        z.writestr("ages/prefab_characters/prefab_hero/521_florentino/skill/U1B2.xml", "<Project />")
        z.writestr("prefab_characters/prefab_hero/132_makeboluo/skill/skinU1E2.xml", "<Project />")
        z.writestr("Prefab_Skill_Effects/10812/Mozi_SkillHud_Cutin.bytes", b"\x01\x02")
        z.writestr("Prefab_Characters/Prefab_Hero/521_Florentino/52105_Model.assetbundle", b"MESH_DATA")
        z.writestr("Audio/Vietnamese/52105_Voice.bnk", b"AUDIO_DATA")

    report = sanitize_modskin_zip(src, dst)
    assert report["removed_count"] == 3
    assert report["kept_count"] == 2
    with zipfile.ZipFile(dst, "r") as z:
        names = set(z.namelist())
        assert "Prefab_Characters/Prefab_Hero/521_Florentino/52105_Model.assetbundle" in names
        assert "Audio/Vietnamese/52105_Voice.bnk" in names
        assert all(not is_unsafe_age_entry(n) for n in names)


def test_sanitize_catalog_preserves_and_merges_excluded_skins():
    raw = {"excludedSkins": {"108": [12]}, "heroOptions": []}
    cleaned = sanitize_catalog_json(raw, extra_excluded={"108": [15], "521": [7]})
    assert cleaned["excludedSkins"]["108"] == [12, 15]
    assert cleaned["excludedSkins"]["521"] == [7]
    assert cleaned["_ktaov_meta"]["safe_mode"] is True
