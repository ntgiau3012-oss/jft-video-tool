# Video hạ tầng – bất động sản

Nhánh `ha-tang`: bộ dựng video dọc 1080×1920 về hạ tầng, quy hoạch, sân bay và lô đất. Nhánh này độc lập, không chứa công cụ JFT.

- Hướng dẫn đầy đủ: `.claude/skills/video-ha-tang-bds/SKILL.md`
- Mã nguồn: `bds/`; kịch bản và nguồn số liệu từng video: `bds/episodes/`
- Dựng một tập: `cd bds && ./make.sh episodes/<tên>.json` → `output/<tên>.mp4`
- Đóng gói skill: `python3 bds/tools/pack_skill.py`

Ảnh báo chí, dữ liệu bản đồ và thông tin liên hệ (`bds/contact.json`) không lưu trong kho.
