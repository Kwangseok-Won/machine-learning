/* Kinematics math for the day-2 page. Same formulas as the English code in R/en/03-kinematics.
   Pure functions, angles in rad, lengths in m. Works in the browser (window.KM) and in node (module.exports). */
(function (root) {
  'use strict';
  const { sin, cos, atan2, acos, sqrt, abs, PI } = Math;
  const UPPER_ARM = 0.4, FOREARM = 0.3;
  const LINK_LENGTHS = [0.4, 0.3, 0.2];

  const deg = (r) => r * 180 / PI;
  const rad = (d) => d * PI / 180;
  const norm = (v) => sqrt(v.reduce((s, x) => s + x * x, 0));
  const sub = (a, b) => a.map((x, i) => x - b[i]);
  const add = (a, b) => a.map((x, i) => x + b[i]);
  const scale = (a, k) => a.map((x) => x * k);
  const matVec = (M, v) => M.map((row) => row.reduce((s, x, j) => s + x * v[j], 0));
  const matMul = (A, B) => A.map((row) => B[0].map((_, j) => row.reduce((s, x, k) => s + x * B[k][j], 0)));
  const transpose = (M) => M[0].map((_, j) => M.map((row) => row[j]));
  const eye = (n) => Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? 1 : 0)));
  // Python's % keeps the sign of the divisor; JS's does not
  const pyMod = (a, m) => ((a % m) + m) % m;
  const wrap = (a) => pyMod(a + PI, 2 * PI) - PI;
  const isClose = (a, b) => abs(a - b) <= 1e-8 + 1e-5 * abs(b);   // numpy.isclose defaults

  /* ---------- two-link arm (two_link.py) ---------- */
  function armPoints(q, l1 = UPPER_ARM, l2 = FOREARM) {
    const elbow = [l1 * cos(q[0]), l1 * sin(q[0])];
    const tip = [elbow[0] + l2 * cos(q[0] + q[1]), elbow[1] + l2 * sin(q[0] + q[1])];
    return [[0, 0], elbow, tip];
  }
  const fk2 = (q, l1, l2) => armPoints(q, l1, l2)[2];

  /* inverse_kinematics2 with every intermediate number kept for display */
  function ik2(target, l1 = UPPER_ARM, l2 = FOREARM) {
    const [x, y] = target;
    const r2 = x * x + y * y;
    const c2 = (r2 - l1 * l1 - l2 * l2) / (2 * l1 * l2);
    const out = { r2, r: sqrt(r2), c2, direction: atan2(y, x), solutions: [] };
    if (abs(c2) > 1) return out;
    const angle = acos(c2);
    const elbows = isClose(abs(c2), 1) ? [angle] : [-angle, angle];
    for (const elbow of elbows) {
      const beta = atan2(l2 * sin(elbow), l1 + l2 * cos(elbow));
      out.solutions.push({ q: [wrap(out.direction - beta), elbow], beta });
    }
    return out;
  }

  function jacobian2(q, l1 = UPPER_ARM, l2 = FOREARM) {
    const s1 = sin(q[0]), c1 = cos(q[0]);
    const s12 = sin(q[0] + q[1]), c12 = cos(q[0] + q[1]);
    return [[-l1 * s1 - l2 * s12, -l2 * s12],
            [l1 * c1 + l2 * c12, l2 * c12]];
  }

  /* numerical_jacobian (b12): central difference, one joint at a time */
  function numericalJacobian(func, q, h = 1e-6) {
    const cols = q.map((_, i) => {
      const dq = q.map((__, j) => (j === i ? h : 0));
      return scale(sub(func(add(q, dq)), func(sub(q, dq))), 1 / (2 * h));
    });
    return transpose(cols);
  }

  /* ---------- SVD-based tools for a 2 x n matrix ---------- */
  // J = U S V^T. Eigen-decompose J J^T (2x2, symmetric) for U and sigma, then v_i = J^T u_i / sigma_i.
  function svd2n(J) {
    const A = matMul(J, transpose(J));
    const a = A[0][0], b = A[0][1], c = A[1][1];
    const mid = (a + c) / 2, rad_ = sqrt(((a - c) / 2) ** 2 + b * b);
    const l1 = mid + rad_;
    let detA = a * c - b * b;
    if (J[0].length === 2) { const dJ = J[0][0] * J[1][1] - J[0][1] * J[1][0]; detA = dJ * dJ; }
    const l2 = l1 > 0 ? Math.max(detA / l1, 0) : 0;
    let u1;
    if (abs(b) > 1e-300) { const n = norm([l1 - c, b]); u1 = [(l1 - c) / n, b / n]; }
    else u1 = a >= c ? [1, 0] : [0, 1];
    const u2 = [-u1[1], u1[0]];
    const s = [sqrt(l1), sqrt(l2)];
    if (J[0].length === 2) s[1] = abs(J[0][0] * J[1][1] - J[0][1] * J[1][0]) / (s[0] || 1);
    const Jt = transpose(J);
    const V = [u1, u2].map((u, i) => (s[i] > 0 ? scale(matVec(Jt, u), 1 / s[i]) : null));
    return { s, U: [u1, u2], V };
  }

  /* Moore-Penrose pseudo-inverse of a 2 x n matrix, numpy's cutoff rcond = 1e-15 * sigma_max */
  function pinv(J) {
    const { s, U } = svd2n(J);
    const Jt = transpose(J);
    const n = Jt.length;
    const P = Array.from({ length: n }, () => [0, 0]);
    for (let i = 0; i < 2; i++) {
      if (!(s[i] > 1e-15 * s[0])) continue;
      const v = scale(matVec(Jt, U[i]), 1 / s[i]);           // v_i
      for (let r = 0; r < n; r++) { P[r][0] += v[r] * U[i][0] / s[i]; P[r][1] += v[r] * U[i][1] / s[i]; }
    }
    return P;
  }

  /* damped_inverse (b18): J^T (J J^T + lambda^2 I)^-1 */
  function dampedInverse(J, lambda) {
    const A = matMul(J, transpose(J));
    A[0][0] += lambda * lambda; A[1][1] += lambda * lambda;
    const d = A[0][0] * A[1][1] - A[0][1] * A[1][0];
    const Ainv = [[A[1][1] / d, -A[0][1] / d], [-A[1][0] / d, A[0][0] / d]];
    return matMul(transpose(J), Ainv);
  }

  /* one step of numerical IK on the two-link arm (b15: pinv, b21: DLS) */
  function ikStep2(q, target, opts = {}) {
    const { method = 'pinv', lambda = 0.05, maxStep = null, lower = null, upper = null } = opts;
    let e = sub(target, fk2(q));
    const n = norm(e);
    if (maxStep && n > maxStep) e = scale(e, maxStep / n);
    const J = jacobian2(q);
    const inv = method === 'pinv' ? pinv(J) : dampedInverse(J, lambda);
    let next = add(q, matVec(inv, e));
    if (lower && upper) next = next.map((x, i) => Math.min(Math.max(x, lower[i]), upper[i]));
    return next;
  }

  /* ---------- three-link arm (b22) ---------- */
  function cumsum(q) { let s = 0; return q.map((x) => (s += x)); }
  function tip3(q, L = LINK_LENGTHS) {
    const c = cumsum(q);
    return [L.reduce((s, l, k) => s + l * cos(c[k]), 0), L.reduce((s, l, k) => s + l * sin(c[k]), 0)];
  }
  function points3(q, L = LINK_LENGTHS) {
    const c = cumsum(q); const pts = [[0, 0]];
    for (let k = 0; k < L.length; k++) { const p = pts[k]; pts.push([p[0] + L[k] * cos(c[k]), p[1] + L[k] * sin(c[k])]); }
    return pts;
  }
  function jacobian3(q, L = LINK_LENGTHS) {
    const c = cumsum(q);
    const J = [[0, 0, 0], [0, 0, 0]];
    for (let i = 0; i < 3; i++) {
      for (let k = i; k < 3; k++) { J[0][i] -= L[k] * sin(c[k]); J[1][i] += L[k] * cos(c[k]); }
    }
    return J;
  }
  function nullSpace(J) {                         // I - J^+ J
    const P = matMul(pinv(J), J);
    return eye(J[0].length).map((row, i) => row.map((x, j) => x - P[i][j]));
  }
  function solve3(qStart, target, iterations = 100) {
    let q = qStart.slice();
    for (let k = 0; k < iterations; k++) q = add(q, matVec(pinv(jacobian3(q)), sub(target, tip3(q))));
    return q;
  }
  /* b22 null-space walk: per step, move along I - J^+J, then fix the small tip error */
  function nullStep(q, target, z) {
    let next = add(q, matVec(nullSpace(jacobian3(q)), z));
    next = add(next, matVec(pinv(jacobian3(next)), sub(target, tip3(next))));
    return next;
  }

  /* ---------- transforms (arm_tools.py, b09_dh.py) ---------- */
  function transform(R, p) { return [[...R[0], p[0]], [...R[1], p[1]], [...R[2], p[2]], [0, 0, 0, 1]]; }
  const I3 = () => eye(3);
  const translation = (p) => transform(I3(), p);
  function Rx(a) { return [[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]; }
  function Rz(a) { return [[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]; }
  function axisRotation(k, angle) {               // Rodrigues' formula
    const K = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]];
    const K2 = matMul(K, K);
    const R = I3().map((row, i) => row.map((x, j) => x + sin(angle) * K[i][j] + (1 - cos(angle)) * K2[i][j]));
    return transform(R, [0, 0, 0]);
  }
  /* DH row with angles in rad: Rz(theta) Tz(d) Tx(a) Rx(alpha) */
  function dh(theta, d, a, alpha) {
    return matMul(transform(Rz(theta), [0, 0, d]), transform(Rx(alpha), [a, 0, 0]));
  }
  const EXAMPLE_ARM = [
    ['waist', [0, 0, 0.10], [0, 0, 1]],
    ['shoulder', [0, 0, 0.10], [0, 1, 0]],
    ['elbow', [0, 0, 0.30], [0, 1, 0]],
    ['wrist1', [0, 0, 0.25], [0, 0, 1]],
    ['wrist2', [0, 0, 0.05], [0, 1, 0]],
    ['wrist3', [0, 0, 0.05], [0, 0, 1]],
  ];
  const TIP_POSITION = [0, 0, 0.05];
  function forwardKinematics(q, arm = EXAMPLE_ARM, tip = TIP_POSITION) {
    let T = eye(4); const frames = [];
    arm.forEach(([, position, axis], i) => {
      T = matMul(matMul(T, translation(position)), axisRotation(axis, q[i]));
      frames.push(T);
    });
    frames.push(matMul(T, translation(tip)));
    return frames;
  }

  const KM = {
    UPPER_ARM, FOREARM, LINK_LENGTHS, EXAMPLE_ARM, TIP_POSITION,
    deg, rad, norm, sub, add, scale, matVec, matMul, transpose, eye, wrap,
    armPoints, fk2, ik2, jacobian2, numericalJacobian, svd2n, pinv, dampedInverse, ikStep2,
    tip3, points3, jacobian3, nullSpace, solve3, nullStep,
    transform, translation, Rx, Rz, axisRotation, dh, forwardKinematics,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = KM;
  else root.KM = KM;
})(typeof window !== 'undefined' ? window : globalThis);
