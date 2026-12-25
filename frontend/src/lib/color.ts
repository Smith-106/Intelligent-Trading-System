/**
 * OKLCH -> sRGB/Hex/RGBA conversion utilities for Canvas/WebGL charts (W3-PR3).
 *
 * Uses the exact Björn Ottosson OKLab <-> linear sRGB matrices matching
 * `scripts/wcag_audit.py` so lightweight-charts v4 canvas series always receive
 * valid `#rrggbb` / `rgba(r, g, b, a)` colors instead of invalid `oklch(...)66`
 * string concatenations.
 */

const OKLCH_RE = /^oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?(?:\s*\/\s*([\d.]+)(%?))?\s*\)$/i;

export interface RgbTuple {
  r: number;
  g: number;
  b: number;
}

function linearToGamma(c: number): number {
  const clamped = Math.max(0, Math.min(1, c));
  if (clamped <= 0.0031308) {
    return 12.92 * clamped;
  }
  return 1.055 * clamped ** (1 / 2.4) - 0.055;
}

export function parseOklch(input: string): { l: number; c: number; h: number } | null {
  const match = OKLCH_RE.exec(input.trim());
  if (!match) return null;
  const rawL = Number(match[1]);
  const l = match[2] === "%" ? rawL / 100 : rawL;
  const c = Number(match[3]);
  const h = Number(match[4]);
  if (!Number.isFinite(l) || !Number.isFinite(c) || !Number.isFinite(h)) return null;
  return { l, c, h };
}

export function oklchToRgb(l: number, c: number, h: number): RgbTuple {
  const hRad = (h * Math.PI) / 180;
  const a = c * Math.cos(hRad);
  const b = c * Math.sin(hRad);

  const l_ = l + 0.3963377774 * a + 0.2158037573 * b;
  const m_ = l - 0.1055613458 * a - 0.0638541728 * b;
  const s_ = l - 0.0894841775 * a - 1.2914855480 * b;

  const l3 = l_ * l_ * l_;
  const m3 = m_ * m_ * m_;
  const s3 = s_ * s_ * s_;

  const rLin = +4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3;
  const gLin = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3;
  const bLin = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3;

  return {
    r: Math.round(linearToGamma(rLin) * 255),
    g: Math.round(linearToGamma(gLin) * 255),
    b: Math.round(linearToGamma(bLin) * 255),
  };
}

function toHexByte(n: number): string {
  return Math.max(0, Math.min(255, Math.round(n)))
    .toString(16)
    .padStart(2, "0");
}

export function oklchToHex(input: string, fallback: string): string {
  const parsed = parseOklch(input);
  if (!parsed) return fallback;
  const { r, g, b } = oklchToRgb(parsed.l, parsed.c, parsed.h);
  return `#${toHexByte(r)}${toHexByte(g)}${toHexByte(b)}`;
}

export function oklchToRgba(input: string, alpha: number, fallback: string): string {
  const clampedAlpha = Math.max(0, Math.min(1, alpha));
  const parsed = parseOklch(input);
  if (parsed) {
    const { r, g, b } = oklchToRgb(parsed.l, parsed.c, parsed.h);
    return `rgba(${r}, ${g}, ${b}, ${clampedAlpha})`;
  }
  const hexMatch = /^#([0-9a-f]{6})$/i.exec(input.trim());
  if (hexMatch) {
    const hex = hexMatch[1];
    if (hex) {
      const r = parseInt(hex.slice(0, 2), 16);
      const g = parseInt(hex.slice(2, 4), 16);
      const b = parseInt(hex.slice(4, 6), 16);
      return `rgba(${r}, ${g}, ${b}, ${clampedAlpha})`;
    }
  }
  return fallback;
}

export function resolveCssColorToHex(raw: string, fallback: string): string {
  const trimmed = raw.trim();
  if (!trimmed) return fallback;
  if (trimmed.startsWith("#") || trimmed.startsWith("rgb")) return trimmed;
  return oklchToHex(trimmed, fallback);
}

export function resolveCssColorToRgba(raw: string, alpha: number, fallback: string): string {
  const trimmed = raw.trim();
  if (!trimmed) return fallback;
  return oklchToRgba(trimmed, alpha, fallback);
}
