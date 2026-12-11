(function (global) {
  "use strict";

  const PRESETS = {
    easy: {
      id: "easy",
      label: "Ages 4-8 Easy (10x10)",
      cols: 10,
      rows: 10,
      strokeWidth: 3.4,
      recommendedBookId: "big-mazes-kids-4-8-vol-2",
    },
    medium: {
      id: "medium",
      label: "Ages 6-8 Medium (14x14)",
      cols: 14,
      rows: 14,
      strokeWidth: 2.8,
      recommendedBookId: "big-mazes-kids-4-8-vol-7",
    },
    "senior-large-print": {
      id: "senior-large-print",
      label: "Large Print Senior (12x12)",
      cols: 12,
      rows: 12,
      strokeWidth: 4.2,
      recommendedBookId: "large-print-mazes-seniors-book-1",
    },
  };

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function normalizeSeed(raw) {
    const n = Number.parseInt(String(raw ?? 40821), 10);
    if (!Number.isFinite(n) || n < 1) return 40821;
    return Math.min(999999, Math.max(1, n));
  }

  function generateMazeData(options) {
    const opts = options || {};
    const preset = PRESETS[opts.difficulty] || PRESETS.easy;
    const seed = normalizeSeed(opts.seed);
    const includeSolution = Boolean(opts.includeSolution);
    const cols = preset.cols;
    const rows = preset.rows;
    const rand = mulberry32(seed);

    // Walls: [top, right, bottom, left]
    const cells = Array.from({ length: rows }, () =>
      Array.from({ length: cols }, () => ({
        walls: [true, true, true, true],
        visited: false,
      }))
    );

    const dirs = [
      { dc: 0, dr: -1, wall: 0, opp: 2 },
      { dc: 1, dr: 0, wall: 1, opp: 3 },
      { dc: 0, dr: 1, wall: 2, opp: 0 },
      { dc: -1, dr: 0, wall: 3, opp: 1 },
    ];

    const stack = [{ c: 0, r: 0 }];
    cells[0][0].visited = true;

    while (stack.length > 0) {
      const cur = stack[stack.length - 1];
      const neighbors = [];
      for (const d of dirs) {
        const nc = cur.c + d.dc;
        const nr = cur.r + d.dr;
        if (nc >= 0 && nc < cols && nr >= 0 && nr < rows && !cells[nr][nc].visited) {
          neighbors.push({ nc, nr, wall: d.wall, opp: d.opp });
        }
      }
      if (neighbors.length === 0) {
        stack.pop();
        continue;
      }
      const pick = neighbors[Math.floor(rand() * neighbors.length)];
      cells[cur.r][cur.c].walls[pick.wall] = false;
      cells[pick.nr][pick.nc].walls[pick.opp] = false;
      cells[pick.nr][pick.nc].visited = true;
      stack.push({ c: pick.nc, r: pick.nr });
    }

    // Open start (top-left) and finish (bottom-right)
    cells[0][0].walls[3] = false;
    cells[rows - 1][cols - 1].walls[1] = false;

    // BFS to verify solvability and compute shortest solution path
    const queue = [{ c: 0, r: 0 }];
    const parent = new Map();
    const key = (c, r) => `${c},${r}`;
    parent.set(key(0, 0), null);

    while (queue.length > 0) {
      const cur = queue.shift();
      if (cur.c === cols - 1 && cur.r === rows - 1) break;
      for (const d of dirs) {
        if (cells[cur.r][cur.c].walls[d.wall]) continue;
        const nc = cur.c + d.dc;
        const nr = cur.r + d.dr;
        if (nc < 0 || nc >= cols || nr < 0 || nr >= rows) continue;
        const k = key(nc, nr);
        if (!parent.has(k)) {
          parent.set(k, cur);
          queue.push({ c: nc, r: nr });
        }
      }
    }

    const goalKey = key(cols - 1, rows - 1);
    const solution = [];
    if (parent.has(goalKey)) {
      let node = { c: cols - 1, r: rows - 1 };
      while (node) {
        solution.push(node);
        node = parent.get(key(node.c, node.r));
      }
      solution.reverse();
    }

    const pad = 24;
    const cellSize = Math.floor(432 / Math.max(cols, rows));
    const width = pad * 2 + cols * cellSize;
    const height = pad * 2 + rows * cellSize;

    const wallSegments = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const x = pad + c * cellSize;
        const y = pad + r * cellSize;
        const w = cells[r][c].walls;
        if (w[0]) wallSegments.push(`M${x},${y}L${x + cellSize},${y}`);
        if (w[1]) wallSegments.push(`M${x + cellSize},${y}L${x + cellSize},${y + cellSize}`);
        if (w[2]) wallSegments.push(`M${x},${y + cellSize}L${x + cellSize},${y + cellSize}`);
        if (w[3]) wallSegments.push(`M${x},${y}L${x},${y + cellSize}`);
      }
    }

    let solutionMarkup = "";
    if (includeSolution && solution.length > 0) {
      const pts = solution
        .map((pt) => `${pad + pt.c * cellSize + cellSize / 2},${pad + pt.r * cellSize + cellSize / 2}`)
        .join(" ");
      solutionMarkup = `<polyline points="${pts}" fill="none" stroke="#1D4ED8" stroke-width="${Math.max(
        3,
        cellSize * 0.24
      ).toFixed(1)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.88" />`;
    }

    const startY = pad + cellSize / 2;
    const endX = pad + cols * cellSize;
    const endY = pad + (rows - 1) * cellSize + cellSize / 2;

    const svg = [
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="Solvable ${preset.label} printable maze seed ${seed}">`,
      `<rect width="${width}" height="${height}" fill="#FFFFFF" />`,
      solutionMarkup,
      `<path d="${wallSegments.join("")}" fill="none" stroke="#141413" stroke-width="${preset.strokeWidth}" stroke-linecap="square" />`,
      `<circle cx="${pad - 10}" cy="${startY}" r="5" fill="#1D4ED8" />`,
      `<polygon points="${endX + 4},${endY - 5} ${endX + 14},${endY} ${endX + 4},${endY + 5}" fill="#141413" />`,
      `</svg>`,
    ].join("");

    return {
      difficulty: preset.id,
      label: preset.label,
      seed,
      cols,
      rows,
      solvable: solution.length > 0,
      solutionLength: solution.length,
      includeSolution,
      recommendedBookId: preset.recommendedBookId,
      svg,
    };
  }

  global.BooksMazeGenerator = {
    PRESETS,
    generateMazeData,
  };
})(typeof window !== "undefined" ? window : globalThis);
