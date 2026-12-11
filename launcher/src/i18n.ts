import { extraLocales, zhCNExtra, zhTWExtra } from './locales/extra'
import { zhCN } from './locales/zh-CN'
import { zhTW } from './locales/zh-TW'
import type { Language } from './types'

export const LAUNCHER_LANGUAGES: readonly [Language, string][] = [
  ['en', 'English'],
  ['zh-CN', '简体中文'],
  ['zh-TW', '繁體中文'],
  ['es', 'Español'],
  ['pt-BR', 'Português (Brasil)'],
  ['fr', 'Français'],
  ['de', 'Deutsch'],
  ['ru', 'Русский'],
  ['it', 'Italiano'],
  ['pl', 'Polski'],
  ['tr', 'Türkçe'],
  ['ko', '한국어'],
]

const SUPPORTED = new Set<string>(LAUNCHER_LANGUAGES.map(([code]) => code))
const ZH_CN_MERGED: Record<string, string> = { ...zhCN, ...zhCNExtra }

// zh-TW 合併順序（後者優先）：
//   1. zhTW — 完整繁中字典（928 條，由 @megumiss 的 zh-CN 翻成台灣繁中）
//   2. zhTWExtra — zhCNExtra 的繁中對照（v0.5.5 新增控制項，4 條）
//   3. extraLocales['zh-TW'] — 手寫補充（v0.5.5 新增控制項，15 條）
// 三者 key 不重疊（重複的已合併進 zh-TW.ts，只留一份），所以順序只是保險；
// 查不到的 key 會 fallback 英文原文，絕不破版。
const ZH_TW_MERGED: Record<string, string> = {
  ...zhTW,
  ...zhTWExtra,
  ...(extraLocales['zh-TW'] ?? {}),
}

let language: Language = 'en'

export function setLanguage(value: unknown): Language {
  language = typeof value === 'string' && SUPPORTED.has(value) ? (value as Language) : 'en'
  document.documentElement.lang = language
  return language
}

export function getLanguage(): Language {
  return language
}

function lookup(source: string): string {
  if (language === 'en') return source
  if (language === 'zh-CN') {
    return Object.hasOwn(ZH_CN_MERGED, source) ? ZH_CN_MERGED[source] : source
  }
  if (language === 'zh-TW') {
    return Object.hasOwn(ZH_TW_MERGED, source) ? ZH_TW_MERGED[source] : source
  }
  const table = extraLocales[language]
  return table && Object.hasOwn(table, source) ? table[source] : source
}

/** Translates `source` into the active launcher language, falling back to English. */
export function t(source: string, ...args: (string | number)[]): string {
  const text = lookup(source)
  return args.length ? text.replace(/\{(\d+)\}/g, (key, index) => String(args[Number(index)] ?? key)) : text
}
