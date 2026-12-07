"use strict";

function nominalID(a, w, formulation) {
  if (a <= 0 || w <= 0) throw new Error("amplitude and width must be > 0");
  const ratio = a / w;
  if (formulation === "shannon") return Math.log2(ratio + 1);
  if (formulation === "welford") return Math.log2(ratio + 0.5);
  if (formulation === "fitts") {
    if (2 * ratio <= 1) throw new Error("fitts requires 2A/W > 1");
    return Math.log2(2 * ratio);
  }
  throw new Error("unknown formulation: " + formulation);
}

function trialGeometry(start, target, hit) {
  const dx = target[0] - start[0];
  const dy = target[1] - start[1];
  const length = Math.hypot(dx, dy);
  if (length < 1e-12) return null;
  const ux = dx / length, uy = dy / length;
  const hx = hit[0] - start[0], hy = hit[1] - start[1];
  const a = hx * ux + hy * uy;
  const dxErr = (hit[0] - target[0]) * ux + (hit[1] - target[1]) * uy;
  const r = Math.hypot(hit[0] - target[0], hit[1] - target[1]);
  return { a: a, dx: dxErr, r: r };
}

function sampleSD(values) {
  const n = values.length;
  if (n < 2) throw new Error("need at least 2 values");
  const mean = values.reduce((s, v) => s + v, 0) / n;
  return Math.sqrt(values.reduce((s, v) => s + (v - mean) ** 2, 0) / (n - 1));
}

function effectiveWidth(dxs, coeff) {
  return (coeff || 4.133) * sampleSD(dxs);
}

function effectiveID(de, we) {
  if (we <= 0 || de <= 0) return null;
  return Math.log2(de / we + 1);
}

function throughput(ide, mtSeconds) {
  if (ide === null || ide === undefined || mtSeconds <= 0) return null;
  return ide / mtSeconds;
}

function targetPositions(n, amplitude, cx, cy) {
  const radius = amplitude / 2;
  const out = [];
  for (let i = 0; i < n; i++) {
    const angle = -Math.PI / 2 + (2 * Math.PI * i) / n;
    out.push([cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)]);
  }
  return out;
}

function sequenceOrder(n) {
  if (n % 2 === 0 || n < 3 || n > 15) throw new Error("n must be odd, 3 to 15");
  const order = [0];
  let i = 0;
  for (let k = 0; k < n; k++) {
    i = (i + (n + 1) / 2) % n;
    order.push(i);
  }
  return order;
}

function conditionOrder(participantIndex, nConditions) {
  const r = participantIndex % nConditions;
  const out = [];
  for (let k = 0; k < nConditions; k++) out.push((r + k) % nConditions);
  return out;
}

function scaleFor(viewW, viewH, maxA, maxW) {
  const scaleW = viewW / (maxA + maxW);
  const scaleH = viewH / (maxA + maxW);
  return Math.min(1, scaleW, scaleH);
}

function isHit(point, center, width) {
  const dist = Math.hypot(point[0] - center[0], point[1] - center[1]);
  return dist <= width / 2 + 1e-9;
}

function summarize(rows) {
  const byCond = {};
  for (const r of rows) {
    const key = r.condition;
    if (!byCond[key]) byCond[key] = [];
    byCond[key].push(r);
  }
  const result = [];
  for (const cond of Object.keys(byCond).sort()) {
    const trials = byCond[cond];
    const geoms = trials.map(t => trialGeometry(
      [t.start_x, t.start_y], [t.target_x, t.target_y], [t.hit_x, t.hit_y]
    )).filter(g => g !== null);
    if (geoms.length < 3) continue;
    const dxs = geoms.map(g => g.dx);
    const de = geoms.reduce((s, g) => s + g.a, 0) / geoms.length;
    const we = effectiveWidth(dxs);
    const ide = effectiveID(de, we);
    const mtMean = trials.reduce((s, t) => s + t.movement_time_ms, 0) / trials.length / 1000;
    const tp = throughput(ide, mtMean);
    const errors = trials.filter(t => t.hit === 0).length;
    result.push({
      condition: cond,
      trials: trials.length,
      errors: errors,
      mt_mean_ms: mtMean * 1000,
      we: we,
      ide: ide,
      tp: tp,
    });
  }
  return result;
}

function toCsv(rows) {
  const header = "participant,device,block,trial,amplitude,width,start_x,start_y,target_x,target_y,hit_x,hit_y,movement_time_ms,hit,condition";
  const lines = rows.map(r =>
    [r.participant, r.device, r.block, r.trial, r.amplitude, r.width,
     r.start_x, r.start_y, r.target_x, r.target_y, r.hit_x, r.hit_y,
     r.movement_time_ms, r.hit, r.condition].join(",")
  );
  return header + "\n" + lines.join("\n") + "\n";
}

if (typeof module !== "undefined") {
  module.exports = {
    nominalID, trialGeometry, sampleSD, effectiveWidth, effectiveID,
    throughput, targetPositions, sequenceOrder, conditionOrder,
    scaleFor, isHit, summarize, toCsv,
  };
}
