# AOV ModSkin Clean (`KH4NHTU0N9/aov`)

Kho dữ liệu **ModSkin An Toàn ("Chế độ an toàn")** cho **KT AOV iOS (`AWSCognito.framework`)**, giúp hạn chế lỗi **trận ảo (desync Lockstep)** khi sử dụng Unlock Skin hoặc Mod File.

---

## 1. Cấu trúc kho dữ liệu

* [`data.json`](data.json): Danh mục Unlock Skin, Thông báo hạ gục, Trang bị, Nút chiêu thức và Lính đọc bởi `AWSCognito.framework`.
  * Giữ nguyên và cho phép bổ sung bảng **`excludedSkins`** (loại trừ các skin 3S / Hợp tác dễ lệch tick khi Unlock Skin).
* [`scripts/sanitize_modskin.py`](scripts/sanitize_modskin.py): Công cụ làm sạch gói `.zip` ModSkin trước khi phát hành.
  * Tự động loại bỏ các file kịch bản logic chiêu thức **AGE Action** (`ages/.../*.xml`, `prefab_characters/.../skill/*.xml`, `SkillHud_Cutin`).
  * Giữ lại phần tài nguyên hình ảnh (`Prefab_Characters`, model 3D, texture, âm thanh) để **không làm lệch timeline tick Lockstep của trận đấu**.
* [`tests/test_sanitize.py`](tests/test_sanitize.py): Bộ kiểm thử tự động kiểm tra quá trình lọc file `Age XML`.

---

## 2. Cách sử dụng `sanitize_modskin.py`

### Lọc gói `.zip` ModSkin trước khi đưa lên GitHub / Dropbox:
```bash
python3 scripts/sanitize_modskin.py zip --in raw_3s_pack.zip --out packs/clean_pack.zip
```

> **Lưu ý:** Khi loại bỏ `Age XML`, tướng vẫn đổi được ngoại hình 3S/Collab và âm thanh an toàn (tránh trận ảo), nhưng hiệu ứng chiêu thức sẽ chạy theo chiêu mặc định của skin gốc.

### Cập nhật & kiểm tra `data.json`:
```bash
python3 scripts/sanitize_modskin.py catalog --in data.json --out data.json
```

### Chạy kiểm thử tự động:
```bash
pytest -v
```
