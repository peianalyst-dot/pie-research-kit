# PIE Research Kit v1.1｜公開資料投資研究入門套件

> **4 份文件，貼進 AI 就能開始。**
> 一套以公開資料為基礎的投資研究方法：市場風險、AI 產業鏈、個股分析，以及事後檢查判斷對不對。

- 版本：v1.1.0
- 語言：台灣繁體中文
- 授權：MIT（見 [`LICENSE`](LICENSE)）
- 下載：[https://github.com/peianalyst-dot/pie-research-kit](https://github.com/peianalyst-dot/pie-research-kit)

---

## 1. 怎麼用

1. 把 `kit/` 裡的 4 份文件貼進 ChatGPT、Claude、Gemini 或 Grok。
2. 附上想研究的標的與公開資料（註明日期）。
3. 提問，例如「依這套方法分析 ○○ 公司」。

## 2. 套件內容

```
├── README.md            本說明
├── LICENSE              MIT 授權條款
├── manifest.json        版本與 kit/ 各檔案的 SHA-256 校驗清單
├── pie_kit_update.py    更新工具（只用 Python 3 標準函式庫）
├── kit/                 更新時由官方版本覆寫
│   ├── 01-quickstart-and-style.md    快速上手與報告寫法
│   ├── 02-market-and-ai-chain.md     市場風險與 AI 產業鏈
│   ├── 03-stock-analysis.md          個股分析：8 維度與料敵為深
│   ├── 04-scorecard-and-check.md     績效檢查與發佈前自我檢查
│   └── CHANGELOG.md                  版本紀錄
└── local/               你的自訂區：更新永遠不會動
```

| 檔案 | 內容 |
|---|---|
| `kit/01-quickstart-and-style.md` | 三步驟開始、四個角色、先講結論的報告順序、手機好讀規則、白話寫法 |
| `kit/02-market-and-ai-chain.md` | 市場風險儀表、信用利差警戒水位、AI 產業鏈 9 層地圖、各層強弱比較 |
| `kit/03-stock-analysis.md` | 8 維度評分、競爭定位四選一、料敵為深、AI 威脅檢查三問、估值原則 |
| `kit/04-scorecard-and-check.md` | 報酬計算方式、檢查期間、命中判定、發佈前 5 項自我檢查 |
| `kit/CHANGELOG.md` | 版本紀錄 |

## 3. 核心原則

- **門檻寫清楚**：每個判斷都有可以檢查的條件。
- **先寫失效條件**：每個立場都附「什麼情況代表看錯了」。
- **料敵為深**：對技術顛覆與中國競爭，假設對手更強、更快。
- **缺資料就寫缺**：查不到寫「未取得」，資料偏舊標「偏舊」，不補估。
- **先講結論**：報告開頭先給判斷，細節放後面。

## 4. 更新套件

```bash
python3 pie_kit_update.py --check     # 只檢查是否有新版本
python3 pie_kit_update.py             # 下載並套用更新
python3 pie_kit_update.py --rollback  # 還原到最近一次更新前的版本
```

- 更新只會變更 `kit/` 與 `manifest.json`，並先備份到 `.backup/`。
- 新版沒有的舊檔會被移除；`local/` 永遠不會被更動。
- 懂 Git 的讀者也可以直接 `git pull`。

## 5. 回饋

- 在 [GitHub Issues](https://github.com/peianalyst-dot/pie-research-kit/issues) 提出。
- 請附上使用的檔案與版本、測試標的與資料日期，以及你的建議。

## 6. 公開邊界

- 只使用公開資料的方法，不包含任何授權數據。
- 不包含任何人的持股或個人化配置。
- 所有立場都是研究判斷，請以條件句理解：「若…，則觀察…」。

---
*免責聲明：本文件整理自公開資料與量化研究方法，僅供產業研究與方法學習參考，不構成任何投資建議或買賣推薦，請自行評估風險。*
