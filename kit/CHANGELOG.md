# 版本紀錄（CHANGELOG）

本檔記錄 PIE Research Kit 的公開版本變更，以及採納的讀者回饋。

格式參考 Keep a Changelog；版本號採語意化版本（主版本.次版本.修訂）。

---

## [1.0.0] - 2026-12-24（首次公開版）

### 新增
- 系統總覽與四角色架構（`README.md`）
- 角色說明與 Skill 模板：
  - 01 資料底座
  - 02 總經與 AI 產業鏈分析師
  - 03 量化訊號掃描
  - 04 四大師會診＋Reality Check
- 框架：
  - Beta 風險儀表 v2
  - AI 產業鏈：12 條核心論點、9 層地圖、28 項指標、AI 信用溫度計
  - 個股 8 維度深度分析與「料敵為深」壓力測試
  - 績效評測與系統迭代 Scorecard v1（三類輸出對應系統風險、AI 投組、個股績效評測；Shadow Mode 與防過擬合規則；個股績效範圍限定為 0050 與 S&P 500 成分股）
- 讀者回饋 Issue 範本（`.github/ISSUE_TEMPLATE/`）：
  - P0 數據或事實勘誤
  - P1 框架或指標優化提案
  - P2 產業或個股研究許願
  - 注意：Issue 範本位於 `kit/` 之外，不在 OTA manifest 受管範圍，隨 repo 或安裝包一起取得。

### OTA 更新
- 新增 `manifest.json`（版本與 SHA-256 校驗清單）與 `pie_kit_update.py`（`--check`、更新、`--rollback`、`--build-manifest`）。
- 目錄分為 OTA 受管區 `kit/` 與讀者自訂區 `local/`；更新不會覆蓋 `local/`。
- 角色 02、03、04 的 Skill 開頭加入版本檢查提示。

### 已知限制
- v1.0 的角色與框架只提供說明文件與 Skill 模板；另附一支只用 Python 標準函式庫的 OTA 更新工具 `pie_kit_update.py`。
- 套件載點：https://github.com/peianalyst-dot/pie-research-kit；授權條款：MIT（`LICENSE`）。

### 讀者回饋
- （尚無）

---

## 下一版候選（規劃中）
- 手機閱讀版型規範
- 以公開資料重做的範例輸出
- 依讀者回饋調整的規則說明
