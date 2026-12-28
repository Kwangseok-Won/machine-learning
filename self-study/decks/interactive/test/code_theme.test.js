import assert from "node:assert/strict"
import test from "node:test"
import { palettes, resolvePalette } from "../code_theme.js"

function luminance(hex) {
  assert.match(hex, /^#[0-9a-f]{6}$/i)
  return hex
    .slice(1)
    .match(/../g)
    .reduce((sum, byte, i) => {
      const c = parseInt(byte, 16) / 255
      const linear = c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
      return sum + [0.2126, 0.7152, 0.0722][i] * linear
    }, 0)
}

function contrast(a, b) {
  const x = luminance(a),
    y = luminance(b)
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)
}

test("System follows the OS and explicit choices win", () => {
  assert.equal(resolvePalette({}, false), palettes.light)
  assert.equal(resolvePalette({}, true), palettes.dark)
  for (const mode of [false, true]) {
    for (const name of ["light", "dark", "black", "catppuccin"]) {
      const theme = name === "light" ? "light" : "dark"
      const palette = name === theme ? undefined : name
      assert.equal(resolvePalette({ theme, palette }, mode), palettes[name])
    }
  }
})

for (const p of Object.values(palettes)) {
  test(
    p.name +
      " text, ANSI, line numbers and cursor remain legible when selected",
    () => {
      assert.equal(p.ansi.length, 16)
      assert.notEqual(p.selection, p.selectionInactive)
      assert.notEqual(p.selection, p.background)
      const inks = [
        p.foreground,
        p.muted,
        p.error,
        p.accent,
        p.cursor,
        ...p.ansi,
      ]
      for (const paper of [
        p.background,
        p.gutter,
        p.activeLine,
        p.selection,
        p.selectionInactive,
      ]) {
        for (const ink of inks) {
          const ratio = contrast(paper, ink)
          assert.ok(
            ratio >= 4.5,
            ink + " on " + paper + " has contrast " + ratio.toFixed(2)
          )
        }
      }
    }
  )
}
