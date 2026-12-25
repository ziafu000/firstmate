# 🕯️ Nhật ký một que nến — 30s 3D cartoon (16:9)

Que nến cute thức dậy, tự thắp lửa, nhảy nhót; gió thổi tắt lửa, nến buồn;
nến tự thắp lại → lửa biến thành hình trái tim.

- **Engine:** Blender 4.5 (EEVEE Next), **720 frames @ 24fps**, 1920×1080
- **Build:** `blender --background --python script/build_scene.py` → `cartoon.blend`
- **Render:** `./render.sh` (chạy khi máy rảnh — không render full trong phiên làm việc)
- **Story (5 shots):** A sleep/wake · B thử thắp · C lửa bật + dance · D gió tắt, buồn · E relight + heart flame

## Key files
| File | Vai trò |
|---|---|
| `script/build_scene.py` | Toàn bộ scene + animation (deterministic, chạy lại từ đầu) |
| `cartoon.blend` | Scene đã build |
| `render.sh` | Render PNG frames → `cartoon.mp4` |

## Known quirks (Blender 4.5)
- Một Action chỉ chứa fcurve cùng data-block type → insert keys OB (scale/loc) **trước**, shape-key keys (KE) **sau**.
- `BLENDER_EEVEE_NEXT` (không phải `BLENDER_EEVEE`).
- Heart flame = shape key morph "heart" trên `flameOuter`/`flameInner` + crossfade outer→inner.
