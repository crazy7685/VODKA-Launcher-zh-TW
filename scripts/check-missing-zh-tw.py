#!/usr/bin/env python3
"""檢查 VODKA 啟動器繁體中文覆蓋率。

用法（在 vodka-zh-tw/ 目錄）：
    python3 scripts/check-missing-zh-tw.py [--output missing-translations.md] [--strict]

做法（仿 MiniXS 的 check-missing-zh-tw.py）：
- 解析 launcher/src/locales/zh-TW.ts（完整繁中字典，928 條）、
  extra.ts 的 zhTWExtra 與 extraLocales['zh-TW']（v0.5.5 補充），
  合併為繁中覆蓋集合（缺翻譯時 i18n.ts 會 fallback 英文，不破版）。
- 掃描 launcher/src/*.ts 裡 t('...') / t("...") 的 key（字面量 key），
  以及 controls.ts 定義資料（label / description / help / placeholder /
  choice label）與 main.ts 顯示字串（HTML 文字節點、title/aria-label/
  placeholder 屬性、setNotice / textContent 字串），對照字典。
- 輸出：已接 t() 數、未接顯示字串數、缺翻譯數與清單。

注意：這個腳本是「檢查」工具，不是翻譯工具；翻譯在 zh-TW.ts 裡人工維護。
只用 Python 標準函式庫，不呼叫任何付費 API。
"""
import argparse
import json
import re
import sys
from pathlib import Path

# Windows GitHub runner 的 Python 預設 stdout 是 cp1252，印中文會
# UnicodeEncodeError 導致整個 workflow 失敗（2026-12-11 VODKA #1）。
# 強制改成 UTF-8，印不出來的字元用 ? 取代也不會炸掉。
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "launcher" / "src"
LOCALES = SRC / "locales"


def parse_double_quoted_dict(path: Path) -> dict[str, str]:
    """解析 "key": "value" 格式的字典（如 zh-CN.ts / zh-TW.ts）。"""
    d: dict[str, str] = {}
    for m in re.finditer(
        r'^\s*"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"\s*,?\s*$',
        path.read_text(encoding="utf-8"),
        re.M,
    ):
        d[json.loads('"' + m.group(1) + '"')] = json.loads('"' + m.group(2) + '"')
    return d


def _balanced_block(text: str, start: int) -> str:
    j = text.index("{", start)
    depth = 0
    for k in range(j, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[j + 1 : k]
    return ""


def parse_single_quoted_dict(block: str) -> dict[str, str]:
    d: dict[str, str] = {}
    for m in re.finditer(
        r"""(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|([A-Za-z0-9_]+))\s*:\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""",
        block,
    ):
        k = m.group(1) or m.group(2) or m.group(3)
        v = m.group(4) or m.group(5) or ""
        d[k] = v.replace("\\'", "'").replace('\\"', '"')
    return d


def load_zh_tw() -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    zh_tw = parse_double_quoted_dict(LOCALES / "zh-TW.ts")
    extra_text = (LOCALES / "extra.ts").read_text(encoding="utf-8")
    m = re.search(r"export const zhTWExtra.*?=\s*\{", extra_text, re.S)
    zh_tw_extra = parse_single_quoted_dict(_balanced_block(extra_text, m.start())) if m else {}
    m2 = re.search(r"'zh-TW':\s*\{", extra_text)
    extra_zh_tw = parse_single_quoted_dict(_balanced_block(extra_text, m2.start())) if m2 else {}
    return zh_tw, zh_tw_extra, extra_zh_tw


def ts_unescape(s: str) -> str:
    """還原 TS 字串字面量裡的跳脫（\\ → \、\' → '、\" → "、\n → 換行）。"""
    return (
        s.replace("\\\\", "\x00")
        .replace("\\'", "'")
        .replace('\\"', '"')
        .replace("\\n", "\n")
        .replace("\\t", "\t")
        .replace("\x00", "\\")
    )


def t_literal_keys(src_text: str) -> set[str]:
    return {
        ts_unescape(m.group(2))
        for m in re.finditer(r"""(?<![\w.])t\(\s*(['"])((?:(?!\1).)*)\1""", src_text)
    }


def definition_strings(src_text: str) -> set[str]:
    """controls.ts 定義資料裡的顯示字串（label/description/help/placeholder/choice）。"""
    out: set[str] = set()
    for line in src_text.splitlines():
        for pat in [
            r"""\b(?:label|description|help|placeholder|title|pad)\s*:\s*'((?:[^'\\]|\\.)*)'""",
            r"""\[\s*'[^']*'\s*,\s*'((?:[^'\\]|\\.)*)'\s*\]""",
        ]:
            for mm in re.finditer(pat, line):
                out.add(ts_unescape(mm.group(1)))
    for mm in re.finditer(r"""^\s{2}\w+:\s*'((?:[^'\\]|\\.)*)',?\s*$""", src_text, re.M):
        out.add(ts_unescape(mm.group(1)))
    return out


def display_strings(src_text: str) -> set[str]:
    """main.ts 顯示字串：HTML 文字節點、title/aria-label/placeholder、setNotice/textContent。"""
    out: set[str] = set()
    for m in re.finditer(r">([^<>${}][^<>${}]*?)<", src_text):
        s = re.sub(r"\s+", " ", m.group(1)).strip().replace("&amp;", "&")
        if len(s) >= 2 and re.search(r"[A-Za-z]{2,}", s):
            out.add(s)
    for m in re.finditer(r'''(?:title|aria-label|placeholder)="([^"$`]{2,120})"''', src_text):
        s = m.group(1).strip().replace("&amp;", "&")
        if re.search(r"[A-Za-z]{2,}", s) and "${" not in s:
            out.add(s)
    for pat in [
        r"""setNotice\(\s*'((?:[^'\\]|\\.)*)'""",
        r"""textContent\s*=\s*'((?:[^'\\]|\\.)*)'""",
        r"""(?:\.title|pill\.title)\s*=\s*'((?:[^'\\]|\\.)*)'""",
    ]:
        for m in re.finditer(pat, src_text):
            s = ts_unescape(m.group(1))
            if len(s) >= 2 and re.search(r"[A-Za-z]{2,}", s):
                out.add(s)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="檢查 VODKA 啟動器繁中覆蓋率")
    ap.add_argument("--output", help="把缺翻譯清單寫到此檔案（Markdown）")
    ap.add_argument("--strict", action="store_true", help="有 t() key 缺翻譯時以 exit 1 結束")
    args = ap.parse_args()

    zh_tw, zh_tw_extra, extra_zh_tw = load_zh_tw()
    merged: set[str] = set(zh_tw) | set(zh_tw_extra) | set(extra_zh_tw)
    zh_cn = parse_double_quoted_dict(LOCALES / "zh-CN.ts")
    overlap_extra = set(extra_zh_tw) & set(zh_tw)
    overlap_extra_keys = set(zh_tw_extra) & (set(zh_tw) | set(extra_zh_tw))

    main_ts = (SRC / "main.ts").read_text(encoding="utf-8")
    controls_ts = (SRC / "controls.ts").read_text(encoding="utf-8")
    palette_ts = (SRC / "palette.ts").read_text(encoding="utf-8")

    t_keys = set()
    t_calls = 0
    for name, text in [("main.ts", main_ts), ("controls.ts", controls_ts), ("palette.ts", palette_ts)]:
        t_calls += len(re.findall(r"(?<![\w.])t\(", text))
        t_keys |= t_literal_keys(text)
    t_missing = sorted(k for k in t_keys if k not in merged)

    defs = definition_strings(controls_ts)
    defs_missing = sorted(
        k for k in defs if k not in merged and re.search(r"[A-Za-z]{2,}", k) and " " in k
    )
    defs_untranslatable = sorted(
        k
        for k in defs
        if k not in merged
        and k not in defs_missing
        and not re.fullmatch(r"[0-9×.,%\-–— ]+", k)
    )

    disp = display_strings(main_ts)
    disp_in_dict = sorted(k for k in disp if k in merged)
    disp_missing = sorted(k for k in disp if k not in merged)

    print(f"zh-CN 字典：{len(zh_cn)} 條")
    print(f"zh-TW 字典：{len(zh_tw)} 條（+ zhTWExtra {len(zh_tw_extra)} 條 + extra.ts zh-TW {len(extra_zh_tw)} 條）")
    print(f"繁中覆蓋 key 合計：{len(merged)} 條")
    print(f"extra.ts zh-TW 與 zh-TW.ts 重複 key：{len(overlap_extra)} 條（應為 0，重複的已合併到 zh-TW.ts）")
    print(f"zhTWExtra 與其他字典重複 key：{len(overlap_extra_keys)} 條（應為 0）")
    print(f"t() 呼叫：{t_calls} 處（字面量 key {len(t_keys)} 個，其中動態 key 如 t(def.label) 另計）")
    print(f"t() 字面量 key 缺翻譯：{len(t_missing)} 個")
    for k in t_missing:
        print(f"  缺 t() 翻譯：{k!r}")
    print(f"controls.ts 定義字串：{len(defs)} 個，已在字典：{len(defs) - len(defs_missing) - len([k for k in defs_untranslatable if k in defs])} 個")
    print(f"controls.ts 定義字串缺翻譯（有空格的句子／標籤）：{len(defs_missing)} 個")
    for k in defs_missing:
        print(f"  缺定義翻譯：{k!r}")
    print(f"controls.ts 不翻譯的定義字串（數字／代碼／專有名詞／語言名）：{len(defs_untranslatable)} 個")
    print(f"main.ts 顯示字串（已接 t() 或在字典裡可接）：{len(disp_in_dict)} 個")
    print(f"main.ts 顯示字串不在字典（未接／翻不到，含程式碼片段誤判）：{len(disp_missing)} 個")

    if args.output:
        lines = ["# VODKA 啟動器缺繁中翻譯清單", ""]
        lines.append(f"- zh-TW 字典：{len(zh_tw)} 條；繁中覆蓋 key 合計：{len(merged)} 條")
        lines.append(f"- t() 字面量 key 缺翻譯：{len(t_missing)} 個")
        lines.append(f"- controls.ts 定義字串缺翻譯：{len(defs_missing)} 個")
        lines.append("")
        lines.append("## t() key 缺翻譯")
        lines += [f"- `{k}`" for k in t_missing] or ["- （無）"]
        lines.append("")
        lines.append("## controls.ts 定義字串缺翻譯")
        lines += [f"- `{k}`" for k in defs_missing] or ["- （無）"]
        lines.append("")
        lines.append("## main.ts 顯示字串不在字典（未接／翻不到）")
        lines += [f"- `{k}`" for k in disp_missing] or ["- （無）"]
        Path(args.output).write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"缺翻譯清單已寫到 {args.output}")

    if args.strict and t_missing:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
