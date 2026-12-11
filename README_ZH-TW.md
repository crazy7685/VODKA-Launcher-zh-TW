# VODKA 啟動器繁體中文版（zh-TW）

> 基於上游 **skuza-oss/vodka v0.5.5**（commit `8c65543`，`git clone --depth 1`）
> 授權 **GPL-3.0**，與上游相同。
> 簡中字典原作者 **@megumiss（PR #137）**；繁中版由簡中字典翻成台灣繁中。
> 這不是官方版，是社群繁中翻譯版；遊戲本體的語言仍由遊戲本身決定。

## 結論先說

- **已完成**：完整繁中字典 928 條（台灣用語）、`i18n.ts` 接上繁中字典、啟動器畫面字串接上 `t()` 共 261 處、`tsc --noEmit` 與 `vite build` 通過、建置產物 `dist/assets/*.js` 含有繁中字串、i18n 煙霧測試 16/16 通過。
- **範圍只做啟動器**：不做遊戲內 Rust 核心、F9 HUD、F10 選單，也不做遊戲內文字。`src-tauri/` 完全沒動。
- **不要用啟動器內建的「檢查更新／自動更新」**：它指向官方英文 release，會把中文版蓋回英文版（見「自動更新」一節）。
- **沒有推上 GitHub、沒有動任何 Windows 本機、沒有呼叫付費 API。**

## 切換語言

啟動器設定頁 → 語言 → 選「繁體中文」，立即生效，下次啟動仍保留。
語言選項本身（`zh-TW`）上游已列為合法語言（`src-tauri/src/config.rs`）。

## 改了哪些檔案

**新增（中文版自己的檔案，上游沒有）：**

| 檔案 | 用途 |
|---|---|
| `launcher/src/locales/zh-TW.ts` | 完整繁中字典，928 條。key 是英文原文，value 是台灣繁中。新增字串只加這裡，不要把中文散寫進程式碼 |
| `scripts/check-missing-zh-tw.py` | 檢查覆蓋率的腳本（見「驗證」一節），可重複執行 |
| `missing-translations.md` | 檢查腳本產出的缺翻譯清單 |
| `.github/workflows/build-zh-tw.yml` | GitHub Actions 雲端建置（見「雲端編譯」一節） |
| `README_ZH-TW.md` | 本文件 |

**修改：**

| 檔案 | 改動 |
|---|---|
| `launcher/src/i18n.ts` | `zh-TW` 改查完整字典：`{ ...zhTW, ...zhTWExtra, ...extraLocales['zh-TW'] }`；查不到 fallback 英文原文，絕不破版。合併優先順序見「繁中做法」 |
| `launcher/src/locales/extra.ts` | 新增 `zhTWExtra`（`zhCNExtra` 的繁中對照，4 條）；`extraLocales['zh-TW']` 刪除與 `zh-TW.ts` 重複的 35 條，只留 15 條補充，不再有兩個來源打架 |
| `launcher/src/main.ts` | 261 處顯示字串接上 `t()`（HTML 文字、title／aria-label／placeholder、setNotice、textContent、三元運算子、渲染路徑）。只用字典裡已有的 key，沒有發明新詞；沒有動任何邏輯 |

**沒動的東西**：`src-tauri/` 的 Rust 程式碼（`config.rs`、`updater.rs` 等）、`launcher/src/controls.ts`、`launcher/src/palette.ts`（定義資料本來就由 `main.ts` 渲染時走 `t()`，不需在定義處包 `t()`）、遊戲本體、`crates/`、`shaders/`、`apps/`（不在交付物內）。

## 繁中做法

1. 以 OpenCC 台灣版（`s2twp`）把簡中 928 條轉成繁中，再人工覆寫台灣用語，並逐條抽查。
2. 台灣用語（例）：啟動、設定、瀏覽、軟體、影片、影格（`帧`→`影格`）、著色器、執行環境（`运行库`→`執行環境`）、資料夾、預設、顯示卡、顯示記憶體、快取、載入、儲存、匯入／匯出、自訂、進階、效能、品質、解析度、驗證、套用、重設、還原、登入、聯絡、線上、社群、搜尋、使用者、非同步、執行緒、佇列、磁碟、防毒、重新啟動、當機、分頁檔、內顯、藍牙、震動、空白鍵、手煞車、覆蓋層（overlay）、本機、即時、回饋、檢查碼。
3. 專有名詞留英文：VODKA、DLSS、FSR、FG、MFG、DXR、VRAM、RAM、GPU、LARP、Streamline、XeSS、FidelityFX、Ko-fi、Fluxer；語言名（English、Français、简体中文、繁體中文……）、Series S／X、按鍵名（Esc、Ctrl、Shift、Space）亦留原文。
4. 與上游 `extra.ts` 原有的 50 條繁中對齊：35 條重複的合併進 `zh-TW.ts`（只留一份），其中 16 條採用手寫版的譯法（例：`PC Setup`→`電腦設定`、`Console`→`主控台`、`Prepare Shaders`→`預先編譯著色器`、`Graphics`→`畫面`、`Keybinds`→`按鍵設定`、`Advanced`→`進階`、`Performance Overlay`→`效能覆蓋層`、`Palette Studio`→`調色盤工作室`、`Buy me a Ko-fi`→`贊助 Ko-fi`）；唯一例外是 `Support VODKA`，手寫版用的是中國大陸用語「支持」，已修正為台灣用語「支援」。
5. 合併優先順序（後者優先；三者 key 不重疊，順序只是保險）：`zhTW`（928 條）→ `zhTWExtra`（4 條，`zhCNExtra` 的繁中對照）→ `extraLocales['zh-TW']`（15 條手寫補充）。
6. 同一英文不同意思：字典以英文原文作 key，無法區分上下文；本次只用字典已有的 key，不硬翻。已知限制見「還剩哪些翻不到」。

## 覆蓋數字（接線前 → 接線後，實測）

| 指標 | 接線前 | 接線後 |
|---|---|---|
| 繁中字典 | 只有 `extra.ts` 50 條 | `zh-TW.ts` 928 條 ＋ 補充 19 條，覆蓋 key 合計 **947 條** |
| `main.ts` 的 `t()` 呼叫 | 58 處 | **354 處** |
| `t()` 字面量 key（不重複） | 36 個 | **244 個** |
| `t()` 字面量 key 缺翻譯 | 5 個（皆為 `zhCNExtra` 的 key，現已補上） | **0 個** |
| `main.ts` 字典有、但未接 `t()` 的顯示字串 | 177 個 | **0 個** |

`controls.ts` 定義字串缺翻譯句子前後同為 18 個（11 句實缺＋7 個語言名／專有名詞不翻譯），因為缺的是字典 key；本次修的是**渲染路徑**：路徑欄位、dll 欄位、按鍵綁定動作、調色盤、通知按鈕等原本繞過 `t()` 的地方，現在都會查字典顯示中文。

## 驗證

在本機（Linux VM，無 pnpm，改用 npm；上游是 pnpm 專案，lockfile 仍是 `pnpm-lock.yaml`）驗證：

```sh
cd launcher
npm install
npx tsc --noEmit          # 通過
npm run build             # tsc --noEmit && vite build，通過
```

- 建置產物 `dist/assets/*.js` 含有：啟動遊戲、電腦設定、預設、影格生成、執行環境、超解析、著色器、繁體中文、主控台、非同步運算佇列、贊助 Ko-fi、已自動儲存。
- i18n 煙霧測試 16/16 通過（含合併優先順序、`{0}` 插值、缺翻譯 fallback 英文、簡中不受影響）。
- 檢查腳本：`python3 scripts/check-missing-zh-tw.py [--output missing-translations.md] [--strict]`
  （`--strict` 會在有 `t()` key 缺翻譯時以 exit 1 結束；目前為 0 個。）

已知繼承自簡中字典的 3 處 placeholder 差異（繁中沿用，不影響顯示）：中文不需要英文複數後綴 `{1}`（`{0} runtime{1} missing`、`{0} save{1}`），`{0}: {1} PC Setup {2} not applied yet ({3})` 的 `{2}` 在簡中原文就未使用。

## 雲端編譯（GitHub Actions，給 Gao 用）

不用在自己電腦裝 Git／Node／pnpm／Rust／Visual Studio：

1. 把 `vodka-zh-tw/` 整份推到你自己的 GitHub 倉庫（公開或私人皆可）。
2. 到該倉庫的 Actions → **Build zh-TW Windows exe** → Run workflow（手動觸發）。
3. 跑完後到 Artifacts 下載 **`vodka-launcher-zh-tw-windows`**，裡面有 `VODKA-launcher-zh-TW.exe`＋`SHA256SUMS.txt`，保留 30 天。
4. 把 exe 放到遊戲目錄使用即可；這只是建置，不會公開發布 Release，也不會動到你電腦上的舊版。

工作流程在 `.github/workflows/build-zh-tw.yml`：Windows runner → pnpm → Node 22 → Rust stable → `pnpm install --frozen-lockfile` → `pnpm build`（前端驗證）→ 跑繁中覆蓋檢查 → `npx tauri build --no-bundle` → 上傳 artifact。

## 在 Windows 上本機編譯

需求：Windows 10／11、Node.js 22、pnpm、Rust stable（`rustup`）、Git。

```powershell
git clone <你的中文版 fork 或這份原始碼> vodka-zh-tw
cd vodka-zh-tw\launcher
pnpm install
pnpm build            # 前端編譯驗證（Linux 上已驗證通過）
npx tauri build       # 產出 Windows exe，見 src-tauri/target/release/
```

編好後先開一次，確認主畫面、設定頁是中文，再取代舊版。

## 自動更新（重要）

**不要用啟動器內建「檢查更新／自動更新」。** `src-tauri/src/updater.rs` 寫死上游 `skuza-oss/vodka`：更新檢查先問 `api.github.com/repos/skuza-oss/vodka/releases/latest`，失敗改問 `git.gtahub.st` 映象，資產是 `vodka-win64.zip`。按下去會下載官方英文版，把中文版蓋回去。要更新中文版時，重新跑一次上面的雲端建置，拿新的 artifact 蓋掉舊 exe 即可。

## 還剩哪些翻不到及原因

| 項目 | 原因 |
|---|---|
| 11 句 `controls.ts` 定義句子（`missing-translations.md`：`Command recording threads…`、`DLSS uses NVIDIA Streamline…`、`How far objects and grass are drawn…`、`How many pedestrians spawn…`、`How many road and parked vehicles spawn…`、`Inserts generated frames between rendered frames…`、`Optional MiB cap (LARP_KEPT_MIPS_MB)…`、`Output display resolution. 16:10 sizes…`、`Render at a lower internal resolution…`、`Texture Retention Cache Budget`、`Uses DXGI tearing presents…`） | 上游簡中字典（@megumiss）沒有這些 key；按規則不硬翻，畫面顯示英文 fallback |
| XeSS 提示（`Install XeSS`、`Intel XeSS 3.0.2 Runtime Required`、`Download verified Intel XeSS SR + Frame Gen + XeLL DLLs in one click.`） | 同上，字典無此 key |
| 超解析提示段落（`Recommended Setup:`、`Enable FSR Quality…`、`Native DLSS Frame Gen (RTX 20/30/40/50):…`、`AMD FSR inserts 1 generated frame (2×) on any GPU.`、`Install the … runtime to use this setting.`、兩個 `offHint` XeSS 變體） | 句子被 `<strong>` 標籤或 `${}` 變數切開，字典裡沒有整句 key；只翻片段會破版，留英文 |
| `TITLE_CASE` 兩個選項（`Native / DLAA (Experimental)`、`Ultra Quality (Experimental)`） | 字典只有不帶 `(Experimental)` 的版本，留英文 fallback |
| `Running`、`Translating shaders`（頂部即時狀態） | 字典無此 key |
| Rust 後端回傳的字串（路徑檢查原因、執行期錯誤、設定檔讀取錯誤等） | 後端 `src-tauri/` 不在範圍，刻意沒動 |
| 遠端更新日誌／release 內文、更新橫幅的版本訊息 | 遠端英文內容，本地字典翻不到 |
| FAQ 長文、被 JSX／模板切開的長句 | 同上，字典無整句 key |
| `VODKA by skuza`、GTA VI、VODKA、按鍵名、語言名、Series S／X、數字／代碼／單位（fps、ms） | 品牌、專有名詞、代碼，設計上不翻譯 |

## 之後官方更新怎麼辦

核心原則：**翻譯只活在 `launcher/src/locales/zh-TW.ts`（＋`extra.ts` 的 `zhTWExtra`／`zh-TW` 補充），程式碼只引用 key**，所以更新時只要保留這幾個檔案、補翻新增的 key：

1. 拉取上游新版：`git remote add upstream https://github.com/skuza-oss/vodka.git`（只需一次），`git fetch upstream <新 tag，例如 v0.5.6>`。
2. 開新分支並切到上游 tag，但**保留中文版自己的檔案**：`launcher/src/locales/zh-TW.ts`、`launcher/src/i18n.ts`、`launcher/src/locales/extra.ts`、`scripts/`、`README_ZH-TW.md`、`.github/workflows/build-zh-tw.yml`。
3. 跑 `python3 scripts/check-missing-zh-tw.py --output missing-translations.md`，把新增的 key 補進 `zh-TW.ts`（台灣用語），再跑 `pnpm build` 驗證。

## 交付物內容

```
vodka-zh-tw/
├── README_ZH-TW.md                  # 本文件
├── missing-translations.md          # 缺翻譯清單（檢查腳本產出）
├── scripts/
│   └── check-missing-zh-tw.py       # 覆蓋率檢查腳本
├── .github/workflows/
│   └── build-zh-tw.yml              # 雲端編譯（artifact：vodka-launcher-zh-tw-windows）
└── launcher/                        # 啟動器完整一份（上游 v0.5.5＋繁中修改）
    ├── package.json                 # name larp-launcher，version 0.5.5
    ├── pnpm-lock.yaml / pnpm-workspace.yaml
    ├── index.html / tsconfig.json
    ├── src/                         # 含新增的 locales/zh-TW.ts
    └── src-tauri/                   # 與上游完全相同，未動
```

對應 zip：`vodka-zh-tw-v0.5.5.zip`（排除 `.git`、`node_modules`、`dist`、`target`）。
