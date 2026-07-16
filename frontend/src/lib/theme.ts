import type { BrandColors } from './types'

/**
 * Brand colors from the API may tint the accent only.
 * Core Relace dark palette from design.md stays intact.
 */
export function applyTheme(colors: BrandColors = {}) {
  const root = document.documentElement
  // Prefer brand primary as accent if it has reasonable contrast on dark
  if (colors.primary && isUsableAccent(colors.primary)) {
    root.style.setProperty('--accent-primary', colors.primary)
    root.style.setProperty('--accent-dim', darkenHex(colors.primary, 0.28))
  }
  if (colors.secondary && isUsableAccent(colors.secondary)) {
    root.style.setProperty('--accent-warm', colors.secondary)
  }
}

function isUsableAccent(hex: string): boolean {
  const rgb = parseHex(hex)
  if (!rgb) return false
  // Reject near-white / near-black brand colors that would break the dark system
  const lum = relativeLuminance(rgb)
  return lum > 0.12 && lum < 0.85
}

function parseHex(hex: string): { r: number; g: number; b: number } | null {
  const cleaned = hex.replace('#', '').trim()
  if (cleaned.length === 3) {
    const r = parseInt(cleaned[0]! + cleaned[0]!, 16)
    const g = parseInt(cleaned[1]! + cleaned[1]!, 16)
    const b = parseInt(cleaned[2]! + cleaned[2]!, 16)
    return { r, g, b }
  }
  if (cleaned.length !== 6) return null
  return {
    r: parseInt(cleaned.slice(0, 2), 16),
    g: parseInt(cleaned.slice(2, 4), 16),
    b: parseInt(cleaned.slice(4, 6), 16),
  }
}

function relativeLuminance({ r, g, b }: { r: number; g: number; b: number }) {
  const lin = [r, g, b].map((c) => {
    const s = c / 255
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * lin[0]! + 0.7152 * lin[1]! + 0.0722 * lin[2]!
}

function darkenHex(hex: string, amount: number): string {
  const rgb = parseHex(hex)
  if (!rgb) return hex
  const factor = 1 - amount
  const to = (n: number) =>
    Math.max(0, Math.min(255, Math.round(n * factor)))
      .toString(16)
      .padStart(2, '0')
  return `#${to(rgb.r)}${to(rgb.g)}${to(rgb.b)}`
}
