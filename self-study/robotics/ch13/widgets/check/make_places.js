// Refresh the "html" of every place in places.json from its fields (title, sub, steps, fallback).
// usage: node check/make_places.js
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { renderPlace } from './places_html.js';

const file = join(dirname(fileURLToPath(import.meta.url)), '..', 'places.json');
const places = JSON.parse(readFileSync(file, 'utf8'));
for (const p of places.widgets) p.html = renderPlace(p);
writeFileSync(file, `${JSON.stringify(places, null, 1)}\n`, 'utf8');
console.log(`places.json: ${places.widgets.length} places rendered`);
