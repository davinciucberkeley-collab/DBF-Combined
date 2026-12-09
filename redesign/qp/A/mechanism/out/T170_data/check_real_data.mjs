// Run from dbf-hangar: node <this file>. Reads viewer/data (build output) with the new helpers.
import fs from 'node:fs';
globalThis.document = { createElement: () => ({}) };
const { buildLines, budgetFromRows, goodsTotal } = await import('file:///C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar/viewer/ui/bom_lines.js');
const idx = JSON.parse(fs.readFileSync('viewer/data/index.json'));
for (const d of idx.designs) {
  if (!d.rows) { console.log(d.id, 'no rows file'); continue; }
  const rows = JSON.parse(fs.readFileSync('viewer/data/' + d.rows));
  const lines = buildLines(rows, null), b = budgetFromRows(rows);
  console.log(d.id, 'lines', lines.length, 'withParts', lines.filter((l) => l.parts.length).length, 'verified', lines.filter((l) => l.verified).length,
    'priced', lines.filter((l) => l.cost != null).length, 'goodsFromLines', goodsTotal(lines), 'budgetCheck', JSON.stringify(b), 'index.bom', d.bom ?? null);
}
