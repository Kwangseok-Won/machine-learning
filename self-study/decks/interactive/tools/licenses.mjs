// Writes site/licenses.txt: the copyright lines and license texts of the open-source software that the site hands out.
// The packages of the two bundles come from the build itself (esbuild's metafile), so a new package cannot be forgotten;
// the parts that no bundle holds are listed in OTHERS. usage: node tools/licenses.mjs [--check]
import { build } from "esbuild"
import fs from "node:fs"
import path from "node:path"

const DIR = path.resolve(import.meta.dirname, "..")
const OUT = path.resolve(DIR, "../../site/licenses.txt")
const BUNDLES = [
  ["editor.js", "editor.js (code editor and terminal)"],
  ["viewer.jsx", "decks/figures.js (3D figures of the slide viewers)"],
]
// A package whose npm archive has no license file: the file from its repository, same version.
const FROM_REPOSITORY = { "@react-three/fiber": "react-three-fiber.txt" }
const OTHERS = [
  [
    "Tailwind CSS 4.3.5",
    "ui.css (the look of the buttons, menus and fields)",
    "https://github.com/tailwindlabs/tailwindcss",
    "tailwindcss.txt",
  ],
  [
    "shadcn/ui (the shapes of the buttons, menus and fields)",
    "ui.css",
    "https://github.com/shadcn-ui/ui",
    "shadcn-ui.txt",
  ],
  [
    "Lucide (the icon chevron-down)",
    "ui.css",
    "https://github.com/lucide-icons/lucide",
    "lucide.txt",
  ],
  [
    "three.js r187",
    "the lab archive (.zip)",
    "https://github.com/mrdoob/three.js",
    "three.txt",
  ],
  [
    "MuJoCo 3.17.0 (WebAssembly) and MJCF schema data derived from MuJoCo 3.17.0 and 4.0.1",
    "lab/mujoco.js, lab/mujoco.wasm, the lab archive (.zip), and editor.js (schema data)",
    "https://github.com/google-deepmind/mujoco",
    "mujoco.txt",
  ],
  [
    "URDF schema data derived from urdfdom 6.0.0",
    "editor.js",
    "https://github.com/ros/urdfdom/blob/6.0.0/xsd/urdf.xsd",
    "../../../urdf/LICENSE",
  ],
  [
    "IBM Plex Mono and IBM Plex Sans KR (fonts)",
    "the lab archive (.zip)",
    "https://github.com/IBM/plex",
    "ibm-plex.txt",
  ],
]

const read = (p) =>
  fs
    .readFileSync(p, "utf8")
    .replace(/\r\n/g, "\n")
    .replace(/\u00a9/g, "(c)")
    .trim() // plain ASCII, whatever the server says
const packageOf = (file) => {
  let dir = path.dirname(file)
  while (
    !fs.existsSync(path.join(dir, "package.json")) ||
    !JSON.parse(read(path.join(dir, "package.json"))).name
  )
    dir = path.dirname(dir)
  return dir
}

async function packages(entry) {
  const result = await build({
    entryPoints: [path.join(DIR, entry)],
    bundle: true,
    loader: { ".py": "text", ".css": "text" },
    write: false,
    metafile: true,
    absWorkingDir: DIR,
    outdir: "out",
    logLevel: "error",
  })
  const dirs = new Set()
  for (const output of Object.values(result.metafile.outputs)) {
    for (const [file, use] of Object.entries(output.inputs)) {
      if (file.includes("node_modules") && use.bytesInOutput)
        dirs.add(packageOf(path.resolve(DIR, file)))
    }
  }
  return [...dirs]
    .map((dir) => {
      const { name, version } = JSON.parse(read(path.join(dir, "package.json")))
      const own = fs.readdirSync(dir).find((f) => /^licen[cs]e/i.test(f))
      const file = own
        ? path.join(dir, own)
        : FROM_REPOSITORY[name] &&
          path.join(DIR, "licenses", FROM_REPOSITORY[name])
      if (!file)
        throw new Error(
          `${name} ${version} has no license file; add it to licenses/ and to FROM_REPOSITORY`
        )
      return { name: `${name} ${version}`, text: read(file) }
    })
    .sort((a, b) => (a.name < b.name ? -1 : 1))
}

const RULE = "=".repeat(78)
const parts = [
  "Open-source software in this site",
  "",
  "This file lists the open-source software whose code or fonts the files of this site",
  "contain, with the copyright lines and the license texts. Libraries that a page loads",
  "from a public CDN (React for chapter 13 and the friction cone, Rapier, MathJax, Floating",
  "UI, Pyodide) are not copied into the site and carry their own notices.",
]
for (const [entry, title] of BUNDLES) {
  const groups = new Map() // one text for the packages that share it word for word
  for (const { name, text } of await packages(entry))
    groups.set(text, [...(groups.get(text) || []), name])
  parts.push("", RULE, title)
  for (const [text, names] of groups) parts.push(RULE, ...names, "", text)
}
for (const [name, where, source, file] of OTHERS)
  parts.push(
    "",
    RULE,
    name,
    `in: ${where}`,
    `source: ${source}`,
    RULE,
    read(path.join(DIR, "licenses", file))
  )
const text = parts.join("\n") + "\n"
if (/[^\n -~]/.test(text))
  throw new Error("a character outside ASCII in the license texts")
if (process.argv.includes("--check")) {
  if (!fs.existsSync(OUT) || fs.readFileSync(OUT, "utf8") !== text) {
    console.error(
      "site/licenses.txt is not up to date; run node tools/licenses.mjs"
    )
    process.exit(1)
  }
} else fs.writeFileSync(OUT, text)
console.log(`OK: ${text.length.toLocaleString("en")} characters`)
