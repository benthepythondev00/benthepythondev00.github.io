// Run one n8n Code node from a workflow JSON against a JSON fixture.
// Usage: node scripts/run_n8n_code_node.mjs <workflow.json> <node name> <rows.json> <settings.json>
//
// This is the local stand-in for clicking "Test step" on the Code node: it gives the
// node the same $input.all() and $('Node').first().json calls the workflow uses.

import { readFileSync } from "node:fs";

const [workflowPath, nodeName, rowsPath, settingsPath] = process.argv.slice(2);
if (!workflowPath || !nodeName || !rowsPath || !settingsPath) {
  console.error("usage: run_n8n_code_node.mjs <workflow.json> <node name> <rows.json> <settings.json>");
  process.exit(2);
}

const workflow = JSON.parse(readFileSync(workflowPath, "utf8"));
const node = workflow.nodes.find((n) => n.name === nodeName && n.type === "n8n-nodes-base.code");
if (!node) {
  console.error(`no Code node named "${nodeName}" in ${workflowPath}`);
  process.exit(2);
}

const rows = JSON.parse(readFileSync(rowsPath, "utf8"));
const settings = JSON.parse(readFileSync(settingsPath, "utf8"));

const $input = {
  all: () => rows.map((json) => ({ json })),
};

const $ = (name) => ({
  first: () => ({ json: settings, name }),
});

const run = new Function("$input", "$", node.parameters.jsCode);
const result = run($input, $);
process.stdout.write(JSON.stringify(result ?? null));
