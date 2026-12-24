# PIE Research Kit v1.0｜AI 投資研究系統公開套件

> **不只給結論，連整套研究系統都攤開來。**
> 這是一套以公開資料為基礎的 AI 投資研究方法：包含分析框架、量化底稿、四個分析師角色的 Skill 模板，以及讓結論可被查核的 Reality Check。

- 版本：v1.0.1
- 語言：繁體中文
- 授權：MIT（見 [`LICENSE`](LICENSE)）
- 下載載點：[https://github.com/peianalyst-dot/pie-research-kit](https://github.com/peianalyst-dot/pie-research-kit)

---

## 1. 這套系統在做什麼

PIE 的研究流程把「資料 → 判斷 → 查核」拆成四個角色，每個角色都有固定的規則、門檻與輸出格式：

1. **資料底座**：把行情、總經、財報、籌碼與事件整理成結構化資料，並標示資料日期與缺漏。
2. **總經與 AI 產業鏈分析師**：用 Beta 風險儀表判斷市場風險狀態，再用 AI 9 層產業地圖整理每週與每月的產業立場。
3. **量化訊號掃描**：用 28 項有明確門檻的量化指標，判定每條產業論點是「印證／觀察／警戒」。
4. **四大師會診＋Reality Check**：用價值、理性、GARP、創新四種投資視角會診個股，再逐項核對數字與標籤是否有資料依據。

核心原則：
- **門檻寫清楚**：每個燈號都有可以翻轉的量化條件。
- **程式算數字、LLM 寫論點**：數據擷取、燈號判定、分數加總、Reality Check 數字核對與績效結算由程式執行；LLM 負責語意綜合、尋找反證與論點撰寫；規則變更與投資決策由人核准。
- **先寫失效條件**：每個立場都附「什麼情況代表看錯了」。
- **料敵為深**：對技術顛覆與中國競爭，假設對手更強、更快。
- **缺資料就寫缺**：查不到寫「未取得」，資料偏舊標「偏舊」，不補估。

---

## 2. 系統架構

> **名稱區分**：「市場 Beta 儀表（Macro Beta）」指大盤系統性風險狀態，與個股對大盤敏感度（Stock Beta）不同。

```mermaid
flowchart TD
    A["公開資料<br/>公司申報・公開行情・總經序列・公開新聞"] --> B["01 資料底座<br/>結構化・標日期・標缺漏"]
    B --> C["02 總經與 AI 產業鏈分析師<br/>Beta 風險儀表＋AI 9 層地圖"]
    B --> D["03 量化訊號掃描<br/>28 項 House View 燈號"]
    B --> E["04 四大師會診＋Reality Check<br/>價值・理性・GARP・創新"]
    C --> F["週報（3 分鐘）／月報（深度體檢）"]
    D --> F
    D --> C
    E --> G["個股會診與追問回覆"]
    F --> H["讀者下載・實測・回饋"]
    G --> H
    H --> I["系統迭代筆記<br/>改了哪條規則、採納哪些回饋"]
    I --> C
    I --> D
    I --> E
```

---

## 3. 套件內容與目錄結構

```
kit-v1/
├── README.md            本說明
├── LICENSE              MIT 授權條款
├── manifest.json        版本與每個受管檔案的 SHA-256 校驗清單
├── pie_kit_update.py    OTA 更新工具（只用 Python 3 標準函式庫）
├── kit/                 OTA 受管區：更新時由官方版本覆寫
│   ├── roles/           4 份角色說明與 Skill 模板
│   ├── frameworks/      3 份方法論框架
│   └── CHANGELOG.md     版本紀錄
├── local/               你的自訂區：OTA 永遠不會動
│   ├── README.md
│   ├── overrides.example.json
│   └── .gitignore
└── .backup/             每次更新前自動建立的備份（供 --rollback 還原）
```

| 檔案 | 說明 |
|---|---|
| `kit/roles/01-data-backbone.md` | 資料底座的公開概念與資料品質規則 |
| `kit/roles/02-macro-and-chain-analyst.md` | 總經與 AI 產業鏈分析師的角色與 Skill 模板 |
| `kit/roles/03-sp500-quant-scanner.md` | 量化訊號掃描的角色與 Skill 模板 |
| `kit/roles/04-ai-council-and-reality-check.md` | 四大師會診、Reality Check 與追問回覆的角色與 Skill 模板 |
| `kit/frameworks/beta-risk-gauge-v2.md` | Beta 風險儀表 v2 的計分與遲滯規則 |
| `kit/frameworks/ai-chain-9-layers.md` | 12 條核心論點、9 層產業地圖、28 項指標與 AI 信用溫度計 |
| `kit/frameworks/stock-8d-and-adversarial-stance.md` | 8 維度個股深度分析與「料敵為深」壓力測試 |
| `kit/CHANGELOG.md` | 版本紀錄 |
| `manifest.json` | 目前版本、發佈日期、異動摘要與 `kit/` 各檔案的 SHA-256 |
| `pie_kit_update.py` | 檢查、更新、還原與重建校驗清單 |
| `local/` | 你的觀察清單、自訂權重與分析產出 |

> 自訂設定或改寫的 Skill 請放在 `local/`。直接修改 `kit/` 的內容，下次 OTA 會被官方版本覆蓋（舊檔仍保留在 `.backup/`）。

---

## 4. 如何下載、測試與回饋

**下載**
- 從 [https://github.com/peianalyst-dot/pie-research-kit](https://github.com/peianalyst-dot/pie-research-kit) 下載整個套件（`git clone https://github.com/peianalyst-dot/pie-research-kit.git`，或在 GitHub 頁面選 Code → Download ZIP）。
- 在套件開 Issue：[Issues](https://github.com/peianalyst-dot/pie-research-kit/issues)

**測試（建議流程）**
1. 先讀 `kit/frameworks/` 三份框架，了解門檻與定義。
2. 選一個角色的 Skill 模板，貼進你自己使用的 AI 工具。
3. 準備該標的的公開資料（財報、公開行情、公開總經數據），要求 AI 依模板輸出，並標出每個數字的來源與日期。
4. 對照模板中的 Reality Check 清單，逐項檢查輸出是否有資料依據。

**回饋**
- 在套件載點開 Issue，或在專欄文章留言。
- 建議格式：
  - 使用的檔案與版本
  - 測試的標的與資料日期
  - 哪一條規則不清楚、不合理或難以重現
  - 你的建議改法
- 被採納的回饋會記錄在系統迭代筆記與 `kit/CHANGELOG.md`。

---

## 4.1 更新套件（OTA）

**方式 A：懂 Git 的讀者**
```bash
git pull
```

**方式 B：下載安裝包的讀者（不需要 Git，也不用安裝任何套件）**
```bash
python3 pie_kit_update.py --check     # 只檢查是否有新版本
python3 pie_kit_update.py             # 下載並套用更新
python3 pie_kit_update.py --rollback  # 還原到最近一次更新前的版本
```

更新工具會：
1. 比對本機與來源的 `manifest.json`；
2. 只下載 `kit/` 底下有變動或新增的檔案；
3. 逐檔驗證 SHA-256，任何一檔不符就中止，不變更任何檔案；
4. 更新前把目前的 `kit/` 與 `manifest.json` 備份到 `.backup/<時間>/`；
5. 印出更新／新增／移除的檔案與本次異動摘要。

安全規則：只接受以 `kit/` 開頭、且不含 `..` 的路徑；`local/` 永遠不會被更新或還原程序觸碰。來源版本比本機舊時預設不降版（需要時加 `--allow-downgrade`）。

> `manifest.json` 的 `repo_base_url` 已指向公開載點 `https://raw.githubusercontent.com/peianalyst-dot/pie-research-kit/main`，直接執行即可檢查與更新。要用其他來源（例如 fork）時，可用 `--source <資料夾或網址>` 指定。

**AI 工具版本檢查提示**：角色 02、03、04 的 Skill 開頭已加上一行約定：開始分析前先比對本機 `manifest.json` 與來源最新 `manifest.json` 的版本，有新版就提醒讀者更新，並在輸出中註明使用的套件版本。

**維護者發版**：修改 `kit/` 後執行
```bash
python3 pie_kit_update.py --build-manifest --version 1.0.1 --released-at YYYY-MM-DD --summary "本次異動摘要"
```
即可重算所有 SHA-256 並更新 `manifest.json`。

---

## 5. 公開邊界

- 套件只使用公開資料的概念與方法，不包含任何授權數據。
- 套件不包含任何人的持股或個人化配置。
- 所有立場都是研究判斷，請以條件句理解：「若…，則觀察…」。

---
*免責聲明：本文件整理自公開資料與量化研究方法，僅供產業研究與方法學習參考，不構成任何投資建議或買賣推薦，請自行評估風險。*
