/* The home page story. The eye from the WOLK logo grows legs and walks from Istanbul to
   Hill Rise as the visitor scrolls, then lands above the shop sign and is the logo again.

   Everything is one line of one thickness on a canvas, in two colours. World units: x runs
   along the journey, y is up-negative with the ground at 0. Scroll sets where the eye should
   be; the eye walks there in its own time. The text lives in the page, not in here. */
(function () {
  var band = document.querySelector('.story-band');
  if (!band || !window.Path2D || !window.requestAnimationFrame) return;
  var story = band.querySelector('.story'), pin = band.querySelector('.pin'),
    chapters = [].slice.call(band.querySelectorAll('.ch')),
    canvas = document.createElement('canvas'), g = canvas.getContext('2d');
  if (!g || chapters.length !== 7) return;
  canvas.setAttribute('aria-hidden', 'true');
  pin.insertBefore(canvas, pin.firstChild);
  band.classList.add('live');

  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches,
    CREAM = '#FAF6EE', INK = '#000', PI = Math.PI, sin = Math.sin, cos = Math.cos,
    // where the eye rests in each chapter, how far the camera looks ahead, and its zoom
    STOP = [0, 610, 1880, 2830, 3690, 4680, 5630],
    AHEAD = [0, 10, 0, 85, -10, 70, 0], ZOOM = [1.5, 1, 1, 1, 1, 1.05, 1],
    HOPS = [[650, 770, 70], [2030, 2155, 70], [4020, 4240, 105], [5455, 5630, 85]],
    ROOF = 172, SCALE = .62, BOAT = [770, 2030], SHORE = [692, 2102], SLICE = [3755, 4130];

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function unit(v) { return clamp(v, 0, 1); }
  function mix(a, b, t) { return a + (b - a) * t; }
  function ease(t) { t = unit(t); return t * t * (3 - 2 * t); }
  function along(list, p) { var i = clamp(Math.floor(p), 0, 5); return mix(list[i], list[i + 1], ease(p - i)); }

  /* ── the ground ── */
  function hill(x) { return -78 * ease((x - 5080) / 330); }
  function wave(x, t) { return 3.4 * sin(x * .045 + t * 1.6) + 1.8 * sin(x * .1 - t * 1.1); }
  function boatY(x, t) { return 2.5 * sin(t * 1.5) + wave(x, t) * .5; }

  /* Where the soles are at x, how far out the legs are, and whether it is in the air */
  function path(x, t) {
    var i, h, k, a, b;
    for (i = 0; i < HOPS.length; i++) {
      h = HOPS[i];
      if (x > h[0] && x < h[1]) {
        k = (x - h[0]) / (h[1] - h[0]);
        a = i === 1 ? -36 + boatY(x, t) : hill(h[0]);
        b = i === 0 ? -36 + boatY(x, t) : i === 3 ? hill(5630) - ROOF : 0;
        return { y: mix(a, b, k) - h[2] * 4 * k * (1 - k), air: k,
          legs: i === 0 ? 1 - ease((k - .55) / .45) : i === 1 ? ease(k / .35) : i === 3 ? 1 - ease((k - .6) / .4) : 1 };
      }
    }
    if (x >= BOAT[0] && x <= BOAT[1]) return { y: -36 + boatY(x, t), air: -1, legs: 0, boat: 1 };
    if (x >= 5630) return { y: hill(5630) - ROOF, air: -1, legs: 0 };
    return { y: hill(x), air: -1, legs: ease((x - 6) / 60) };
  }

  /* ── drawing ── */
  var fg = INK, bg = CREAM, px = 1, now = 0, W = 0, H = 0, dpr = 1, wide = false;

  // t draws the line on, from 0 to 1. fill hides what is behind, 'ink' fills it solid
  function line(p, t, len, fill) {
    if (t === 0) return;
    if (fill && (t === undefined || t > .98 || fill === 'ink')) { g.fillStyle = fill === 'ink' ? fg : bg; g.fill(p); }
    if (t !== undefined && t < 1) g.setLineDash([Math.max(.01, len * t), 99999]);
    g.stroke(p); g.setLineDash([]);
  }
  function P(d) { return new Path2D(d); }
  function dot(x, y, r) { g.beginPath(); g.arc(x, y, r, 0, 2 * PI); g.fillStyle = fg; g.fill(); }
  function at(x, y, turn, fn) { g.save(); g.translate(x, y); if (turn) g.rotate(turn); fn(); g.restore(); }

  function steam(x, y, h, n) {
    for (var i = 0; i < n; i++) {
      var q = (now * .22 + i / n) % 1, X = x + (i - (n - 1) / 2) * 15, j;
      g.beginPath();
      for (j = 0; j <= 14; j++) {
        var u = q * 1.5 - .5 + j / 14 * .5;
        if (u < 0 || u > 1) continue;
        var sx = X + sin(u * 7 + i * 2 + now) * 5, sy = y - u * h;
        if (g._s) g.lineTo(sx, sy); else { g.moveTo(sx, sy); g._s = 1; }
      }
      g._s = 0; g.stroke();
    }
  }
  function gull(x, y, s, o) {
    var f = still ? .5 : .5 + .5 * sin(now * 4 + o);
    g.beginPath(); g.moveTo(x - 17 * s, y - 9 * s * f);
    g.quadraticCurveTo(x - 8 * s, y - 11 * s * f - 2, x, y);
    g.quadraticCurveTo(x + 8 * s, y - 11 * s * f - 2, x + 17 * s, y - 9 * s * f); g.stroke();
  }

  var ART = {
    tower: P('M470 0L474 -142M530 0L526 -142M462 -142H538V-150H462ZM468 -150V-172M532 -150V-172M462 -172H538M468 -172L500 -238L532 -172M500 -238V-256M481 -150V-172M494 -150V-172M506 -150V-172M519 -150V-172'),
    towerWin: P('M493 0V-22A7 7 0 0 1 507 -22V0M494 -112V-122A6 6 0 0 1 506 -122V-112ZM494 -66V-76A6 6 0 0 1 506 -76V-66Z'),
    span: P('M745 -46H1240M846 6V-158M858 6V-158M846 -158H858M846 -100H858M1108 6V-158M1120 6V-158M1108 -158H1120M1108 -100H1120M745 -52L852 -156Q983 -8 1114 -156L1240 -46'),
    bridge: P('M1670 6V-44Q1880 -118 2090 -44V6M1670 -54Q1880 -128 2090 -54M1670 -44V-54M2090 -44V-54'),
    arches: P('M1692 6V-6A27 27 0 0 1 1746 -6V6M1758 6V-10A31 31 0 0 1 1820 -10V6M1834 6V-14A46 40 0 0 1 1926 -14V6M1940 6V-10A31 31 0 0 1 2002 -10V6M2014 6V-6A27 27 0 0 1 2068 -6V6'),
    cup: P('M-60 -58C-58 -20 -40 2 -22 6H22C40 2 58 -20 60 -58Z'),
    cupEar: P('M57 -46C84 -52 88 -18 48 -18'),
    carafe: P('M-26 -138L-58 -34Q-66 0 -46 0H46Q66 0 58 -34L26 -138Z'),
    dripper: P('M-62 -216H62L22 -150H-22ZM-38 -150H38V-140H-38Z'),
    dripperEar: P('M54 -204C86 -208 84 -172 38 -176'),
    ribs: P('M-34 -208L-12 -156M0 -208V-156M34 -208L12 -156'),
    kettle: P('M-30 34L-22 -26H22L30 34ZM-14 -26Q0 -42 14 -26M0 -34V-41'),
    spout: P('M-27 20C-62 20 -46 -30 -78 -24M-26 6C-46 6 -40 -38 -76 -34'),
    kettleEar: P('M22 -20C62 -34 66 26 29 22'),
    cake: P('M-92 -34V-112Q-60 -122 -40 -116T6 -119T52 -115T92 -112V-34Z'),
    paper: P('M-98 -34L-103 -128L-86 -119L-74 -133L-60 -121L-44 -132L-30 -119M98 -34L103 -128L88 -118L74 -132L60 -119'),
    burnt: P('M-78 -104Q-40 -112 0 -108T78 -104M-60 -98Q-30 -103 -8 -100M14 -100Q40 -104 58 -98'),
    stand: P('M-116 -34H116M-14 -34Q-10 -10 -40 0H40Q10 -10 14 -34'),
    slice: P('M-52 0V-52L40 -72L58 -58V-6L-52 0ZM-52 -52L58 -58'),
    sliceTop: P('M-36 -58L44 -65M-44 -10L50 -15'),
    pan: P('M-118 -46C-118 -16 -82 -4 0 -4S118 -16 118 -46'),
    handle: P('M112 -34L214 -66Q224 -62 218 -54L116 -22'),
    hob: P('M-92 12H92M-70 12L-60 -2M70 12L60 -2'),
    front: P('M-104 0V-130H104V0M-104 -130H-110V-172H110V-130H104M-90 0V-14H16V-116H-90V-14M-37 -116V-14M34 0V-116H88V0M44 -10V-106H78V-10Z'),
    knob: P('M83 -56V-48'),
    table: P('M-26 -44H26M0 -44V0M-14 0H14M-7 -44V-54H7V-44M7 -52Q14 -51 7 -46'),
    chair: P('M40 0V-28H62V0M62 -28V-62'),
    dog: P('M-24 0H18M-20 0Q-30 -26 -12 -40Q-2 -48 2 -58M2 -58Q0 -78 16 -78L22 -72L34 -68Q36 -60 24 -59Q18 -58 17 -50Q16 -30 14 0M4 -72Q-8 -70 -5 -56Q2 -56 6 -64M2 -2Q4 -16 -2 -22'),
    word: P('M11.25 214.25L21.4 246.9L27.7 246.9L35.6 223.9L43.1 246.9L49.4 246.9L59.4 214.25L54.2 214.25L45.8 238.4L38.3 214.25L33.2 214.25L25.3 238.4L17 214.25ZM101.25 214.25L107.25 214.25L107.25 241.7L123.1 241.7L123.1 246.9L101.25 246.9ZM127.95 214.25L133.8 214.25L133.8 229.8L149.1 214.25L155.6 214.25L143 228.9L155.9 246.9L149.4 246.9L138.6 233.9L133.8 238.75L133.8 246.9L127.95 246.9Z')
  };
  var RAYS = [[0, -25.25, 0, -160], [13.66, -23.13, 43.91, -107.5], [24.79, -18.13, 99.66, -110],
    [34.41, -10.25, 82.41, -41.5], [-34.41, -10.25, -82.41, -41.5], [-24.79, -18.13, -99.66, -110],
    [-13.66, -23.13, -43.91, -107.5]];

  /* The eye. x, y: soles. Built from the logo's own numbers, so at rest it is the logo */
  var eye = { x: 0, v: 0, dir: 1, walk: 0, sway: 0, swayV: 0, lookX: 0, lookY: 0, hop: 0, start: 0 };

  function leg(hx, hy, fx, fy, tilt, d) {
    var L = 18.5, dx = fx - hx, dy = fy - 7 - hy, r = Math.min(Math.hypot(dx, dy), 2 * L - .2),
      a = Math.atan2(dy, dx), b = Math.acos(r / (2 * L)), kx = hx + L * cos(a - b * d), ky = hy + L * sin(a - b * d);
    g.beginPath(); g.moveTo(hx, hy); g.quadraticCurveTo(kx, ky, fx, fy - 7); g.stroke();
    at(fx, fy, tilt * d, function () {
      g.scale(d, 1);
      var shoe = P('M-7 0C-9 -8 -6 -12 -3 -12H3C5 -7 12 -7 15 -4Q17 0 14 0ZM-7 -3H15M4 -9L7 -11M7 -7L10 -9');
      line(shoe, undefined, 0, true);
    });
  }

  function drawEye(pose, bob) {
    var s = SCALE, out = pose.legs, lift = 38 * out, x = eye.x, sole = pose.y - eye.hop,
      cy = sole - lift - 80 * s + bob, d = eye.dir, lean = clamp(eye.v * .012, -.16, .16) * out,
      k, i, r, blink, open = still ? 1 : ease((now - eye.start) / .7), draw = still ? 1 : ease((now - eye.start - .35) / 1);
    if (out > .02) {
      var hipY = sole - lift + bob * .5 - 2, STEP = 86;
      for (k = 1; k >= 0; k--) {
        var c = x / STEP + k * .5, n = Math.floor(c), f = c - n, base = (n + .25 - k * .5) * STEP,
          sw = f < .5 ? 0 : ease((f - .5) * 2), fx = base + sw * STEP,
          up = f < .5 ? 0 : sin((f - .5) * 2 * PI) * 13, tilt = f < .5 ? 0 : .5 * sin((f - .5) * 4 * PI);
        fx = mix(x + (k ? -11 : 11), fx, eye.walk); up *= eye.walk; tilt *= eye.walk;
        var fy = hill(fx) - up;
        if (pose.air >= 0 || eye.hop > 1) {
          var tuck = pose.air >= 0 ? sin(PI * pose.air) : unit(eye.hop / 26);
          fx = mix(fx, x + (k ? -20 : 17) * d, Math.max(tuck, pose.air >= 0 ? .6 : 0));
          fy = sole - tuck * (k ? 11 : 4); tilt = (k ? .5 : -.35) * tuck;
        }
        fy = mix(hipY + 7, fy, out);
        leg(x + (k ? -8 : 8), hipY, fx, fy, tilt, d);
      }
    }
    at(x, cy, lean, function () {
      g.scale(s, s); g.lineWidth = px / s;
      g.beginPath(); g.arc(0, 21.66, 46.9, 0, 2 * PI); g.arc(0, 33.34, 46.9, 0, 2 * PI); g.fillStyle = bg; g.fill();
      for (i = 0; i < 7; i++) {
        r = RAYS[i];
        var len = Math.hypot(r[2] - r[0], r[3] - r[1]), sway = eye.sway * (len / 135) + (still ? 0 : .012 * sin(now * 1.3 + i)),
          mx = mix(r[0], r[2], .55), my = mix(r[1], r[3], .55),
          ex = r[0] + (r[2] - r[0]) * cos(sway) - (r[3] - r[1]) * sin(sway),
          ey = r[1] + (r[2] - r[0]) * sin(sway) + (r[3] - r[1]) * cos(sway);
        g.beginPath(); g.moveTo(r[0], r[1]);
        if (draw < 1) g.setLineDash([len * draw + .01, 999]);
        g.quadraticCurveTo(mx, my, ex, ey); g.stroke(); g.setLineDash([]);
      }
      g.beginPath(); g.arc(0, 21.66, 46.9, 0, 2 * PI); g.moveTo(46.9, 33.34); g.arc(0, 33.34, 46.9, 0, 2 * PI); g.stroke();
      // a blink every few seconds, sometimes two
      k = still ? 0 : (now - eye.start) % 4.6; blink = k > 4.3 ? Math.abs(cos((k - 4.3) / .3 * PI)) : 1;
      if (now - eye.start > 9 && k > 4 && k < 4.3) blink = Math.abs(cos((k - 4) / .3 * PI));
      g.save(); g.translate(eye.lookX, 27.5 + eye.lookY); g.scale(open, Math.max(.07, blink) * open);
      dot(0, 0, 15.94); g.restore();
    });
    eye.cy = cy + 27.5 * s;
  }

  function boat(x) {
    at(x, 6 + boatY(x, now), .035 * sin(now * 1.2), function () {
      line(ART.cupEar); line(ART.cup, undefined, 0, true);
      g.beginPath(); g.moveTo(-46, -34); g.quadraticCurveTo(0, -26, 46, -34); g.stroke();
    });
  }
  function water(a, b) {
    var x, row;
    for (row = 0; row < (wide ? 3 : 2); row++) {
      g.beginPath();
      for (x = a; x <= b; x += 6) {
        if (row && sin(x * .021 + row * 2.4 + now * .25) < .15) { g._w = 0; continue; }
        var y = wave(x + row * 90, now * (1 - row * .2)) + 6 + row * 17;
        if (x === a || !g._w) { g.moveTo(x, y); g._w = 1; } else g.lineTo(x, y);
      }
      g._w = 0; g.stroke();
    }
  }
  function ground(a, b, shown) {
    g.beginPath(); g.moveTo(a, hill(a));
    for (var x = a; x < b; x += 10) g.lineTo(x, hill(x));
    g.lineTo(b, hill(b));
    if (shown < 1) g.setLineDash([Math.max(.01, (b - a) * shown), 99999]);
    g.stroke(); g.setLineDash([]);
  }
  function egg(x, y, s, o) {
    at(x, y, 0, function () {
      g.scale(s, s); g.lineWidth = px / s;
      line(P('M-40 2C-46 -9 -26 -16 -10 -14C6 -20 30 -16 38 -6C48 4 30 13 12 11C-6 17 -34 14 -40 2Z'), undefined, 0, true);
      var k = still ? 0 : (now + o) % 3.4, b = k > 3.1 ? Math.abs(cos((k - 3.1) / .3 * PI)) : 1,
        dx = clamp((eye.x - x) * .05, -6, 6);
      g.beginPath(); g.ellipse(0, -2, 15, 8.5, 0, 0, 2 * PI); g.stroke();
      g.beginPath(); g.ellipse(dx, -3.4, 5.4, 4 * Math.max(.1, b), 0, 0, 2 * PI); g.fillStyle = fg; g.fill();
    });
  }

  function world(cx, half, pose, bob, prog) {
    // seen(x): how much of a thing at x is drawn, as the camera comes near it
    function seen(x, d) { return still ? 1 : unit((cx + half - x + 40) / (d || 170)); }
    function near(a, b) { return b > cx - half - 30 && a < cx + half + 30; }
    var t, X, i;

    ground(-60, SHORE[0], still ? 1 : unit((eye.x + 20) / 120));
    if (near(430, 1260)) {
      t = seen(470); line(ART.tower, t, 160); line(ART.towerWin, t, 70);
      t = seen(760, 420); line(ART.span, t, 520);
      if (t > .7) for (i = 0; i < 11; i++) {
        X = 872 + i * 22; var u = (X - 852) / 262, cable = -156 + 2 * u * (1 - u) * 148;
        g.beginPath(); g.moveTo(X, cable); g.lineTo(X, mix(cable, -46, ease((t - .7) / .3))); g.stroke();
      }
      gull(600 + sin(now * .3) * 26, -205, 1, 0); gull(655 + sin(now * .3 + 1) * 20, -178, .7, 2);
      gull(1190 + sin(now * .26) * 40, -196, .9, 4);
    }
    if (near(SHORE[0], SHORE[1])) {
      t = seen(1670, 420); line(ART.bridge, t, 440, true); line(ART.arches, t, 150);
      g.beginPath(); g.moveTo(SHORE[0], 0); g.lineTo(SHORE[0], 46); g.moveTo(SHORE[1], 0); g.lineTo(SHORE[1], 46); g.stroke();
      water(SHORE[0], SHORE[1]);
    }
    ground(SHORE[1], 6080, 1);

    if (near(2820, 3140)) at(2965, 0, 0, function () {
      t = seen(2910); line(ART.carafe, t, 330); line(ART.dripper, t, 300, true); line(ART.ribs, t, 60); line(ART.dripperEar, t, 90);
      var level = -8 - 78 * ease((prog - 2.55) / .9), ww = 52 + level * .28;
      if (t >= 1) {
        g.beginPath(); g.moveTo(-52, -8); g.quadraticCurveTo(-52, -5, -44, -5); g.lineTo(44, -5); g.quadraticCurveTo(52, -5, 52, -8);
        g.lineTo(ww, level);
        for (i = 12; i >= -12; i--) g.lineTo(ww * i / 12, level + 1.6 * sin(i * .8 + now * 4));
        g.closePath(); g.fillStyle = fg; g.fill();
        i = (now * 1.6) % 1; if (!still) dot(0, mix(-138, level, i * i), 2.6);
        at(66, -250, -.2 + .02 * sin(now * 1.4), function () {
          line(ART.kettleEar); line(ART.kettle, undefined, 0, true); line(ART.spout);
        });
        g.beginPath(); g.moveTo(-18, -262);
        for (i = 1; i <= 8; i++) g.lineTo(-18 - 5 * sin(i / 8 * 1.5) + .8 * sin(i * 1.7 - now * 14), -262 + i * 5.6);
        g.stroke(); steam(0, -222, 0, 0);
      }
    });

    if (near(3420, 3680)) at(3540, 0, 0, function () {
      t = seen(3450); line(ART.stand, t, 240); line(ART.cake, t, 520); line(ART.paper, t, 130); line(ART.burnt, t, 170);
      if (t >= 1) steam(0, -138, 62, 3);
    });
    X = clamp(eye.x + 84, SLICE[0], SLICE[1]);
    if (near(X - 60, X + 60)) at(X, 0, 0, function () { t = seen(3755); line(ART.slice, t, 380, true); line(ART.sliceTop, t, 100); });

    if (near(4650, 5060)) at(4805, 0, 0, function () {
      t = seen(4700); line(ART.hob, t, 190); line(ART.handle, t, 220, true); line(ART.pan, t, 330, true);
      g.beginPath(); g.ellipse(0, -46, 118, 25, 0, 0, 2 * PI); if (t >= 1) { g.fillStyle = bg; g.fill(); }
      if (t < 1) g.setLineDash([560 * t + .01, 9999]); g.stroke(); g.setLineDash([]);
      if (t >= 1) {
        for (i = 0; i < 7; i++) {
          var q = (now * .9 + i * .37) % 1;
          if (!still) dot(-84 + i * 28 + sin(i * 9) * 6, -50 - 46 * 4 * q * (1 - q) * (.35 + .3 * (i % 3)), 1.5);
        }
        for (i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(i * 26 - 6, 10); g.quadraticCurveTo(i * 26 - 5 + 2 * sin(now * 9 + i), 1, i * 26, -1 - 3 * sin(now * 7 + i * 2)); g.quadraticCurveTo(i * 26 + 6, 2, i * 26 + 6, 10); g.stroke(); }
      }
    });
    if (near(4650, 5060) && seen(4700) >= 1) {
      egg(4756, -47 - 1.5 * Math.abs(sin(now * 5)), .98, 0); egg(4850, -44 - 1.5 * Math.abs(sin(now * 5 + 1)), .98, 1.3);
    }

    if (near(5430, 5860)) at(5630, hill(5630), 0, function () {
      t = seen(5530); line(ART.front, t, 460, true); line(ART.knob, t, 10);
      if (t > .6) {
        g.save(); g.globalAlpha = ease((t - .6) / .4); g.translate(-101.04 * SCALE, -SCALE * (108 + 160) - ROOF + 11); g.scale(1.25 * SCALE, 1.25 * SCALE);
        g.fillStyle = fg; g.fill(ART.word); g.lineWidth = 6; g.beginPath(); g.arc(78.68, 230.68, 14.3, 0, 2 * PI); g.stroke(); dot(78.68, 230.68, 3.5); g.restore();
      }
      at(150, 0, 0, function () { t = seen(5760, 90); line(ART.table, t, 60); line(ART.chair, t, 80); if (t >= 1) steam(0, -58, 34, 1); });
      at(-148, 0, 0, function () {
        t = seen(5470); line(ART.dog, t, 190);
        if (t >= 1) {
          dot(17, -70, 1.6); i = still ? 0 : .35 * sin(now * 9);
          g.beginPath(); g.moveTo(-23, -6); g.quadraticCurveTo(-38, -10, -40 + 10 * i, -28 - 4 * i); g.stroke();
        }
      });
    });

    if (!pose.boat && !(pose.air >= 0 && eye.x < 2100)) boat(eye.x > 1200 ? BOAT[1] : BOAT[0]);
    drawEye(pose, bob);
    if (pose.boat || (pose.air >= 0 && eye.x < 2100)) {
      boat(clamp(eye.x, BOAT[0], BOAT[1]));
    }
  }

  /* ── camera, colour and time ── */
  var target = 0, prog = 0, lastScroll = 0, last = 0, touchX = null, touchY = 0, touched = -9, running = false, shown = -1, camX = 0, camY = 0, camZ = 1.5;

  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 2.5); W = pin.clientWidth; H = pin.clientHeight; wide = W > 832;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    read(); if (still || !running) frame(performance.now());
  }
  function read() {
    var r = story.getBoundingClientRect(), p = clamp(-r.top / Math.max(1, r.height - H), 0, 1) * 6;
    if (still) p = Math.round(p);
    if (Math.abs(p - prog) > .0004) lastScroll = performance.now();
    prog = p;
    // the walk pauses around each chapter so there is time to read
    var i = clamp(Math.floor(p), 0, 5); target = mix(STOP[i], STOP[i + 1], ease((p - i - .14) / .72));
  }
  function gaze() {
    var p = [[60, 0], [500, -200], [1980, -60], [2965, -200], [3756, -60], [4800, -46], [5630, -260]][clamp(Math.round(prog), 0, 6)],
      dx, dy, d;
    if (now - touched < 2.5 && touchX !== null) { dx = touchX - eye.sx; dy = touchY - eye.sy; d = Math.hypot(dx, dy) || 1; d = Math.min(1, d / 60) / d; dx *= d; dy *= d; }
    else if (Math.abs(eye.v) > 25) { dx = clamp(eye.v / 90, -1, 1); dy = .1; }
    else if (prog < .25 || prog > 5.8) { dx = .55 * sin(now * .7) * (sin(now * .31) > 0 ? 1 : 0); dy = 0; }
    else { dx = p[0] - eye.x; dy = p[1] - (eye.cy || -60); d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d; }
    if (still) { dx = prog > 5.8 || prog < .2 ? 0 : dx; dy = prog > 5.8 || prog < .2 ? 0 : dy; }
    var k = still ? 1 : .14; eye.lookX += (dx * 17 - eye.lookX) * k; eye.lookY += (dy * 14 - eye.lookY) * k;
  }

  function frame(ms) {
    var dt = last ? clamp((ms - last) / 1000, .001, .05) : .016, i, goal = target;
    last = ms; now = still ? 20 : ms / 1000;
    if (!eye.start) eye.start = still ? 0 : now;
    // never leave the eye hanging in the air when the finger stops
    if (ms - lastScroll > 160) for (i = 0; i < HOPS.length; i++)
      if (goal > HOPS[i][0] && goal < HOPS[i][1]) goal = goal - HOPS[i][0] < (HOPS[i][1] - HOPS[i][0]) / 2 ? HOPS[i][0] - 2 : HOPS[i][1];
    var old = eye.x, gap = goal - eye.x;
    eye.x = still || Math.abs(gap) > 2980 ? goal : eye.x + clamp(gap * (1 - Math.exp(-dt * 6)), -1700 * dt, 1700 * dt);
    if (Math.abs(goal - eye.x) < .15) eye.x = goal;
    var v = still ? 0 : (eye.x - old) / dt / 8; eye.v += (v - eye.v) * .25;
    if (Math.abs(eye.v) > 1.5) eye.dir = eye.v > 0 ? 1 : -1; else if (prog < .1 || Math.abs(gap) < 1) eye.dir = 1;
    eye.walk += ((Math.abs(eye.v) > 1.2 ? 1 : 0) - eye.walk) * (still ? 1 : .16);
    eye.swayV += (-eye.sway * 90 - eye.swayV * 7 - clamp(eye.v, -60, 60) * .32) * dt; eye.sway = still ? 0 : clamp(eye.sway + eye.swayV * dt, -.5, .5);
    if (eye.hopT !== undefined) { i = (now - eye.hopT) / .5; if (i >= 1) { eye.hop = 0; eye.hopT = undefined; } else eye.hop = 46 * 4 * i * (1 - i); }

    var pose = path(eye.x, now), bob = -Math.abs(sin(eye.x / 86 * 2 * PI + PI / 2)) * 3.5 * eye.walk * pose.legs + (still ? 0 : .9 * sin(now * 2) * pose.legs),
      ep = 0; for (i = 0; i < 6; i++) if (eye.x >= STOP[i]) ep = i + unit((eye.x - STOP[i]) / (STOP[i + 1] - STOP[i]));

    // the drawing sits right of the text on wide screens and above it on phones
    var areaW = wide ? W * .52 : W, floor = wide ? H * .8 : H * (.5 - .035 * unit(1 - ep)), fit = Math.min(areaW / 392, (floor - (wide ? 60 : 14)) / 345),
      zoom = along(ZOOM, ep), focus = wide ? W * .7 : W / 2;
    if (ep < 1) zoom = mix(Math.min(1.5, (floor - (wide ? 90 : 118)) / fit / 152), 1, ease(ep));
    var z = fit * zoom, cx = eye.x + along(AHEAD, ep) - (wide ? 55 * unit(1 - Math.abs(ep - 4)) : 0), cy = hill(cx);
    camX = cx; camY = still ? cy : camY + (cy - camY) * .15; camZ = z;
    if (ep > 5) camY = still ? cy : camY;
    eye.sx = focus + (eye.x - camX) * z;
    gaze();

    var half = Math.max(focus, W - focus) / z, big = Math.hypot(W, H),
      dark = eye.x < 4680 ? ease((eye.x - 4310) / 210) : 1 - ease((eye.x - 4940) / 190);
    function paint(ink, paper) {
      fg = ink; bg = paper; g.fillStyle = bg; g.strokeStyle = fg; g.fillRect(0, 0, W, H);
      g.save(); g.translate(focus - camX * z, floor - camY * z); g.scale(z, z);
      px = (wide ? 2.6 : 2.1) / z; g.lineWidth = px; g.lineCap = g.lineJoin = 'round';
      world(camX, half, pose, bob, ep); g.restore();
    }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (dark < 1) paint(INK, CREAM);
    if (dark > 0) {
      g.save();
      if (dark < 1) {
        // the pupil opens until it is the whole room, and closes again on the way out
        g.beginPath(); g.arc(eye.sx + eye.lookX * SCALE * z, floor + ((eye.cy || -60) + eye.lookY * SCALE - camY) * z, mix(15.94 * SCALE * z, big, dark * dark), 0, 2 * PI); g.clip();
      }
      paint(CREAM, INK); g.restore();
    }
    eye.sy = floor + ((eye.cy || -60) - camY) * z;
    band.classList.toggle('dark', dark > .55);

    var c = Math.round(prog), f = Math.abs(prog - c); i = f < (wide ? .2 : .36) ? c : -1;
    if (i !== shown) { shown = i; chapters.forEach(function (el, n) { el.classList.toggle('on', n === i); el.classList.toggle('past', n < prog); }); }
  }
  function loop(ms) { if (!running) return; frame(ms); requestAnimationFrame(loop); }
  function run(on) {
    if (still) { if (on) frame(performance.now()); return; }
    if (on && !running) { running = true; last = 0; requestAnimationFrame(loop); } else if (!on) running = false;
  }

  addEventListener('scroll', function () { read(); if (still) frame(performance.now()); }, { passive: true });
  addEventListener('resize', size);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(size);
  if (!still) {
    addEventListener('pointermove', function (ev) { var r = canvas.getBoundingClientRect(); touchX = ev.clientX - r.left; touchY = ev.clientY - r.top; touched = now; }, { passive: true });
    pin.addEventListener('pointerdown', function (ev) {
      var r = canvas.getBoundingClientRect(); touchX = ev.clientX - r.left; touchY = ev.clientY - r.top; touched = now;
      if (Math.hypot(touchX - eye.sx, touchY - eye.sy) < 90) eye.hopT = now; // touch the eye and it jumps
    }, { passive: true });
  }
  // keyboard: moving focus to a link in another chapter walks there
  chapters.forEach(function (c, n) {
    c.addEventListener('focusin', function () {
      if (Math.round(prog) !== n) scrollTo(0, scrollY + story.getBoundingClientRect().top + (story.offsetHeight - H) * n / 6 + 1);
    });
  });
  size();
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { run(es[es.length - 1].isIntersecting); }).observe(band); else run(true);
  document.addEventListener('visibilitychange', function () { last = 0; });
})();
