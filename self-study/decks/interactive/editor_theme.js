import { HighlightStyle, syntaxHighlighting } from "@codemirror/language"
import { EditorView } from "@codemirror/view"
import { tags as t } from "@lezer/highlight"
import { currentPalette } from "./code_theme.js"

// CodeMirror's language packages all emit Lezer tags. Use the same named
// hues as the terminal so syntax and ANSI text share the contrast checks.
function syntax({ ansi, muted, error }) {
  const [, red, green, yellow, blue, purple, teal] = ansi
  const orange = ansi[11]
  return syntaxHighlighting(
    HighlightStyle.define([
      { tag: t.comment, color: muted, fontStyle: "italic" },
      { tag: [t.keyword, t.modifier, t.tagName, t.self], color: purple },
      {
        tag: [t.string, t.character, t.attributeValue, t.inserted],
        color: green,
      },
      {
        tag: [
          t.number,
          t.atom,
          t.bool,
          t.null,
          t.constant(t.name),
          t.color,
          t.changed,
        ],
        color: orange,
      },
      {
        tag: [t.typeName, t.className, t.namespace, t.unit, t.annotation],
        color: yellow,
      },
      {
        tag: [
          t.function(t.variableName),
          t.function(t.propertyName),
          t.definition(t.name),
          t.standard(t.name),
          t.labelName,
        ],
        color: blue,
      },
      {
        tag: [
          t.operator,
          t.regexp,
          t.escape,
          t.meta,
          t.processingInstruction,
          t.macroName,
        ],
        color: teal,
      },
      { tag: [t.attributeName, t.propertyName, t.deleted], color: red },
      { tag: t.invalid, color: error, textDecoration: "underline wavy" },
      { tag: t.heading, color: blue, fontWeight: "bold" },
      { tag: [t.link, t.url], color: teal, textDecoration: "underline" },
      { tag: t.strong, fontWeight: "bold" },
      { tag: t.emphasis, fontStyle: "italic" },
      { tag: t.strikethrough, textDecoration: "line-through" },
    ])
  )
}

function viewTheme(p) {
  const dark = p.name !== "light"
  const paper = { backgroundColor: p.background, color: p.foreground }
  const gutter = { backgroundColor: p.gutter, color: p.muted }
  const selected = { backgroundColor: p.selection }
  return EditorView.theme(
    {
      "&": { ...paper, colorScheme: dark ? "dark" : "light" },
      ".cm-content": { caretColor: p.cursor },
      ".cm-cursor, .cm-dropCursor": { borderLeft: "2px solid " + p.cursor },
      ".cm-selectionHandle": { backgroundColor: p.cursor },
      ".cm-gutters": { ...gutter, borderRight: "1px solid " + p.rule },
      ".cm-activeLineGutter": {
        color: p.accent,
        backgroundColor: p.activeLine,
        fontWeight: "bold",
      },
      ".cm-activeLine": { backgroundColor: p.activeLine },
      // The drawn selection sits behind the text layer and the active line.
      "&:has(.cm-selectionBackground) .cm-activeLine": {
        backgroundColor: "transparent",
      },
      ".cm-selectionBackground": { backgroundColor: p.selectionInactive },
      "&.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground":
        selected,
      // Reading views and touch devices can use the browser's own selection.
      ".cm-content::selection, .cm-content ::selection": selected,
      ".cm-selectionMatch, .cm-searchMatch": {
        backgroundColor: p.selectionInactive,
      },
      ".cm-searchMatch.cm-searchMatch-selected, &.cm-focused .cm-matchingBracket":
        {
          ...selected,
          outline: "1px solid " + p.accent,
        },
      ".cm-specialChar, &.cm-focused .cm-nonmatchingBracket": {
        color: p.error,
      },
      ".cm-panels, .cm-tooltip, .cm-foldPlaceholder": {
        ...gutter,
        color: p.foreground,
        borderColor: p.rule,
      },
      ".cm-panel .cm-textfield, .cm-panel .cm-button": {
        ...paper,
        backgroundImage: "none",
        borderColor: p.rule,
      },
      ".cm-tooltip-autocomplete ul li[aria-selected]": {
        ...selected,
        color: p.foreground,
      },
      ".cm-completionMatchedText": { color: p.accent, fontWeight: "bold" },
      ".cm-completionDetail, .cm-completionIcon": {
        color: p.muted,
        opacity: "1",
      },
      // Preserve the slide's emphasis and numbered callouts in read-only code.
      ".cm-line i": { color: p.ansi[6] },
      ".cm-line mark": {
        color: p.foreground,
        backgroundColor: p.activeLine,
        boxShadow: "0 0 0 1px " + p.ansi[11],
        padding: 0,
      },
    },
    { dark }
  )
}

// Share the generated style modules between all cells, including lazy mounts.
const themes = new Map()
export function editorTheme(palette = currentPalette()) {
  if (!themes.has(palette))
    themes.set(palette, [viewTheme(palette), syntax(palette)])
  return themes.get(palette)
}
