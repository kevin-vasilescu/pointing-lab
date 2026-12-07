"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const lab = require("../../src/pointing_lab/web/lab.js");

const vectors = JSON.parse(
  fs.readFileSync(path.join(__dirname, "..", "fixtures", "web_vectors.json"), "utf-8")
);

test("targetPositions", () => {
  const got = lab.targetPositions(4, 200, 300, 300);
  const exp = vectors.targetPositions_4_200;
  for (let i = 0; i < 4; i++) {
    assert.ok(Math.abs(got[i][0] - exp[i][0]) < 1e-9);
    assert.ok(Math.abs(got[i][1] - exp[i][1]) < 1e-9);
  }
});

test("sequenceOrder", () => {
  assert.deepStrictEqual(lab.sequenceOrder(9), vectors.sequenceOrder_9);
});

test("conditionOrder", () => {
  assert.deepStrictEqual(lab.conditionOrder(0, 6), vectors.conditionOrder_0_6);
  assert.deepStrictEqual(lab.conditionOrder(7, 6), vectors.conditionOrder_7_6);
});

test("scaleFor", () => {
  assert.ok(Math.abs(lab.scaleFor(1000, 700, 600, 40) - 0.984375) < 1e-9);
  assert.ok(Math.abs(lab.scaleFor(400, 800, 600, 40) - 0.5625) < 1e-9);
  assert.ok(Math.abs(lab.scaleFor(2000, 1500, 600, 40) - 1) < 1e-9);
});

test("isHit", () => {
  assert.strictEqual(lab.isHit([105, 100], [100, 100], 10), true);
  assert.strictEqual(lab.isHit([105.1, 100], [100, 100], 10), false);
});

test("nominalID", () => {
  assert.ok(Math.abs(lab.nominalID(224, 32, "shannon") - 3) < 1e-9);
});

test("sampleSD and effectiveWidth", () => {
  assert.ok(Math.abs(lab.sampleSD([-1, 0, 1]) - 1) < 1e-9);
  assert.ok(Math.abs(lab.effectiveWidth([-1, 0, 1], 4.133) - 4.133) < 1e-9);
});

test("summarize p1 mouse", () => {
  const rows = vectors.p1_mouse_rows;
  const summary = lab.summarize(rows);
  assert.ok(summary.length > 0);
  const overallTp = summary.reduce((s, r) => s + r.tp, 0) / summary.length;
  assert.ok(Math.abs(overallTp - 3.541667) < 1e-5);
});

test("toCsv byte-exact", () => {
  const rows = vectors.page_export_rows;
  const got = lab.toCsv(rows);
  const expected = fs.readFileSync(
    path.join(__dirname, "..", "fixtures", "page_export.csv"), "utf-8"
  );
  assert.strictEqual(got, expected);
});
