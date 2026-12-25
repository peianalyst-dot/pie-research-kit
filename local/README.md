# local/｜你的自訂區（OTA 永遠不會動這裡）

這個資料夾屬於你。`pie_kit_update.py` 更新或還原時，只會覆寫 `kit/` 底下的檔案與根目錄的 `manifest.json`，**永遠不會讀寫、覆蓋或刪除 `local/` 裡的任何檔案**。

## 可以放什麼
- `overrides.json`：你自己的觀察清單、8 維度權重自訂、對 AI 威脅的看法（`ai_disruption_stance`，預設 `cliff`）等設定。範本見 `overrides.example.json`，複製成 `overrides.json` 後再修改。
- 你自己的分析產出（報告、筆記、試算）。
- 你自己改寫的 Skill 版本：建議從 `kit/` 複製一份到 `local/` 再修改，不要直接改 `kit/`，否則下次 OTA 會被官方版本覆蓋（舊檔仍會留在 `.backup/`）。

## 在 AI 工具中使用
把角色 Skill 貼進 AI 工具時，可以一併附上 `local/overrides.json`，請 AI 以你的自訂設定覆蓋官方預設；若自訂設定與框架規則衝突，請 AI 明確指出。

## fork 或上傳到自己的 repo
`local/.gitignore` 已預設忽略 `overrides.json` 與個人產出，避免不小心公開自己的清單。

---
*免責聲明：本文件整理自公開資料與量化研究方法，僅供產業研究與方法學習參考，不構成任何投資建議或買賣推薦，請自行評估風險。*
