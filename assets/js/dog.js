(function () {
  var track = document.querySelector('.dog-track');
  if (!track) return;
  var wrap = track.querySelector('.dog-wrap');
  var dog = track.querySelector('.dog');
  var speech = track.querySelector('.dog-speech');
  if (!wrap || !dog) return;

  // ---------------------------------------------------------------------
  // Pixel art: a small grid drawn with a single box-shadow.
  // Grid is authored facing right; facing left is a mirror at paint time.
  // ---------------------------------------------------------------------
  var PX = 3;
  var GRID_W = 24;
  var GRID_H = 13;
  var DOG_W = GRID_W * PX;

  var COLORS = {
    f: '#c98a55', // fur (brown)
    s: '#a3673a', // shade (ears, tail, far leg)
    l: '#ffffff', // light patch (muzzle, chest, paws, tail tip)
    o: '#1a120b', // outline / eye / nose
    p: '#f28ba0', // tongue (hover-greeting smile only)
  };

  var EYE_X = 18, EYE_Y = 4;

  var EAR = [[17, 0, 's'], [16, 1, 's'], [17, 1, 'l'], [18, 1, 's']];
  // Big round head — the muzzle is folded into the silhouette (colored
  // patches) instead of poking out as a separate protrusion.
  var HEAD = [].concat(
    row([16, 17, 18], 2, 'f'),
    row([15, 16, 17, 18, 19], 3, 'f'),
    row([14, 15, 16, 17, 18, 19, 20], 4, 'f'),
    row([14, 15, 16, 17, 18, 19, 20], 5, 'f'),
    row([15, 16, 17, 18, 19], 6, 'f'),
    row([16, 17, 18], 7, 'f')
  );
  var MUZZLE = [[19, 5, 'l'], [19, 6, 'l'], [18, 6, 'l']];
  var NOSE = [[20, 5, 'o']];
  var EYE = [[EYE_X, EYE_Y, 'o']];
  var HEAD_PARTS = [].concat(EAR, HEAD, MUZZLE, NOSE, EYE);

  function row(xs, y, color) {
    return xs.map(function (x) { return [x, y, color]; });
  }

  var BODY = [].concat(
    row([6, 7, 8, 9, 10, 11, 12, 13, 14, 15], 7, 'f'),
    row([5, 6, 7, 8, 9, 10, 11, 12, 13, 14], 8, 'f'),
    row([5, 6, 7, 8, 9, 10, 11, 12, 13, 14], 9, 'f')
  );
  var CHEST = [[12, 9, 'l'], [13, 9, 'l']];
  var TAIL = [[4, 8, 's'], [3, 7, 's'], [2, 7, 's'], [2, 6, 's'], [2, 5, 's'], [3, 4, 'l'], [4, 4, 'l']];

  var LEGS_STAND = [[7, 10, 'f'], [7, 11, 'l'], [8, 10, 'f'], [8, 11, 'l'], [11, 10, 'f'], [11, 11, 'l'], [12, 10, 'f'], [12, 11, 'l']];
  var LEGS_WALK_A = [[7, 10, 'f'], [7, 11, 'l'], [8, 10, 's'], [11, 10, 's'], [12, 10, 'f'], [12, 11, 'l']];
  var LEGS_WALK_B = [[8, 10, 'f'], [8, 11, 'l'], [7, 10, 's'], [12, 10, 's'], [11, 10, 'f'], [11, 11, 'l']];

  // Sitting pose is drawn from behind — the dog turns its back to the
  // walkway and "faces the page" alongside the visitor, so this is a
  // separate symmetric sprite rather than a mirror of the side-view one.
  var BACK_EAR = [[9, 2, 'f'], [14, 2, 'f'], [9, 3, 'f'], [10, 3, 'f'], [13, 3, 'f'], [14, 3, 'f']];
  var BACK_HEAD = [].concat(
    row([11, 12], 3, 'f'),
    row([9, 10, 11, 12, 13, 14], 4, 'f'),
    row([9, 10, 11, 12, 13, 14], 5, 'f'),
    row([10, 11, 12, 13], 6, 'f')
  );
  var BACK_BODY = [].concat(
    row([8, 9, 10, 11, 12, 13, 14, 15], 7, 'f'),
    row([7, 8, 9, 10, 11, 12, 13, 14, 15, 16], 8, 'f'),
    row([7, 8, 9, 10, 11, 12, 13, 14, 15, 16], 9, 'f'),
    row([8, 9, 10, 11, 12, 13, 14, 15], 10, 'f')
  );
  var BACK_PAWS = [[9, 11, 'l'], [10, 11, 'l'], [13, 11, 'l'], [14, 11, 'l']];
  var BACK_PARTS = [].concat(BACK_EAR, BACK_HEAD, BACK_BODY, BACK_PAWS);
  // Tail root sits near the center of the back (not off to a side) and
  // rises upward as one continuous curl, swinging left/center/right as it
  // wags — cycled quickly (see WAG_SEQUENCE) to read as a happy wag. Reused
  // for both the idle back-view sit and the hover front-view sit (a happy
  // tail flicking into view past either side of the body reads fine both
  // ways at this scale).
  var BACK_TAIL = [
    [[11, 9, 's'], [11, 8, 's'], [10, 7, 's'], [9, 6, 's'], [8, 6, 's'], [7, 5, 'l']],
    [[11, 9, 's'], [12, 8, 's'], [13, 7, 'l']],
    [[12, 9, 's'], [12, 8, 's'], [13, 7, 's'], [14, 6, 's'], [15, 6, 's'], [16, 5, 'l']],
  ];

  // Hover pose: the dog turns to face the visitor instead, with a big
  // visible smiling face. Shares the same seated torso/paws as the back
  // view. Large drooping ears (not small nubs or pointy triangles) are
  // the single strongest "this is a dog" cue at sprite scale, borrowed
  // from classic dog-emoji iconography — paired with a distinct nose and
  // a tall open-mouth grin with a tongue for an unambiguous happy face.
  var FRONT_EAR = [].concat(
    row([7, 8, 15, 16], 3, 'f'),
    row([6, 7, 8, 15, 16, 17], 4, 'f'),
    row([6, 7, 8, 15, 16, 17], 5, 'f'),
    row([7, 8, 15, 16], 6, 's'),
    row([7, 16], 7, 's')
  );
  var FRONT_HEAD = [].concat(
    row([10, 11, 12, 13], 2, 'f'),
    row([9, 10, 11, 12, 13, 14], 3, 'f'),
    row([9, 10, 11, 12, 13, 14], 4, 'f'),
    row([9, 10, 11, 12, 13, 14], 5, 'f'),
    row([9, 10, 11, 12, 13, 14], 6, 'f')
  );
  // Nose bridge: a dark nose flanked by lighter muzzle fur, sitting
  // between the eyes and the mouth.
  var FRONT_NOSE = [[10, 6, 'l'], [11, 6, 'o'], [12, 6, 'o'], [13, 6, 'l']];
  // Big round eyes — solid 2x2 blocks (not thin diagonals) so they stay
  // clearly visible at sprite scale, each with a bright highlight pixel.
  var FRONT_EYES = [
    [9, 4, 'o'], [10, 4, 'o'], [9, 5, 'o'], [10, 5, 'o'],
    [14, 4, 'o'], [13, 4, 'o'], [14, 5, 'o'], [13, 5, 'o'],
    [10, 4, 'l'], [13, 4, 'l'],
  ];
  // Open-mouth grin directly below the nose: a white mouth patch, closed
  // off by a bottom lip line — with a tongue poking out the middle for an
  // unmistakably happy expression. (No separate "corner" dots — those sat
  // isolated at the face's outer edge and just read as stray noise next
  // to the nose.)
  var FRONT_SMILE = [
    [10, 7, 'l'], [11, 7, 'l'], [12, 7, 'l'], [13, 7, 'l'],
    [10, 8, 'o'], [11, 8, 'p'], [12, 8, 'p'], [13, 8, 'o'],
  ];
  var FRONT_PARTS = [].concat(FRONT_EAR, FRONT_HEAD, BACK_BODY, BACK_PAWS, FRONT_NOSE, FRONT_SMILE, FRONT_EYES);

  function buildMap(parts) {
    var map = {};
    parts.forEach(function (p) { map[p[0] + ',' + p[1]] = p[2]; });
    return map;
  }

  // Trace a 1px outline around the outer silhouette of a frame so it reads
  // as crisp pixel art (bold outline, like classic sprite dogs) rather than
  // flat abutting blocks.
  function addOutline(map) {
    var result = {};
    for (var k in map) result[k] = map[k];
    var deltas = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    for (var key in map) {
      var xy = key.split(',');
      var x = +xy[0], y = +xy[1];
      for (var i = 0; i < deltas.length; i++) {
        var nx = x + deltas[i][0], ny = y + deltas[i][1];
        if (nx < 0 || ny < 0 || nx >= GRID_W || ny >= GRID_H) continue;
        var nk = nx + ',' + ny;
        if (!map[nk] && !result[nk]) result[nk] = 'o';
      }
    }
    return result;
  }

  // Layer the tail on top of an already-outlined body, giving the tail its
  // own full black border (even where it meets the body) instead of
  // blending into it.
  function layerTail(bodyWithOutline, tailParts) {
    var tailWithOutline = addOutline(buildMap(tailParts));
    var result = {};
    for (var k in bodyWithOutline) result[k] = bodyWithOutline[k];
    for (var k in tailWithOutline) result[k] = tailWithOutline[k];
    return result;
  }

  var FRAMES = {
    walkA: layerTail(addOutline(buildMap(HEAD_PARTS.concat(BODY, CHEST, LEGS_WALK_A))), TAIL),
    walkB: layerTail(addOutline(buildMap(HEAD_PARTS.concat(BODY, CHEST, LEGS_WALK_B))), TAIL),
    stand: layerTail(addOutline(buildMap(HEAD_PARTS.concat(BODY, CHEST, LEGS_STAND))), TAIL),
    sit0: layerTail(addOutline(buildMap(BACK_PARTS)), BACK_TAIL[0]),
    sit1: layerTail(addOutline(buildMap(BACK_PARTS)), BACK_TAIL[1]),
    sit2: layerTail(addOutline(buildMap(BACK_PARTS)), BACK_TAIL[2]),
    // No tail here — it's hidden behind the body from a front view, and the
    // back-view tail's coordinates overlap the face (eyes/muzzle) anyway.
    hsit: addOutline(buildMap(FRONT_PARTS)),
  };
  // Triangle wave over the 3 tail positions: 0,1,2,1,0,1,2,1,...
  var WAG_SEQUENCE = [0, 1, 2, 1];

  var facingLeft = false;
  var blinking = false;

  function paint(frameKey) {
    var map = FRAMES[frameKey];
    var shadows = [];
    for (var key in map) {
      var xy = key.split(',');
      var x = +xy[0], y = +xy[1];
      var color = map[key];
      if (blinking && x === EYE_X && y === EYE_Y) color = 'f';
      if (facingLeft) x = GRID_W - 1 - x;
      shadows.push((x * PX) + 'px ' + (y * PX) + 'px 0 0 ' + COLORS[color]);
    }
    dog.style.boxShadow = shadows.join(',');
  }

  // ---------------------------------------------------------------------
  // Behavior: wanders back and forth, occasionally turns around or sits
  // down to rest, blinks now and then.
  // ---------------------------------------------------------------------
  var STATE = { WALKING: 0, SITTING: 1, TURNING: 2 };
  var state = STATE.WALKING;
  var dir = 1;
  var pos = -DOG_W;
  var speed = 0.35;
  var walkFrame = 'walkA';
  var wagStep = 0;
  var sitKind = 'back'; // 'back' (idle rest) or 'front' (hover greeting)
  var lastWalkToggle = null;
  var lastSave = null;
  var hovering = false;

  // ---------------------------------------------------------------------
  // Persist position + direction across page navigations (this is a
  // multi-page static site, so every page load re-runs this script from
  // scratch) so the dog picks up roughly where it left off instead of
  // always restarting from the left edge.
  // ---------------------------------------------------------------------
  var STORAGE_KEY = 'dogState';

  function saveState() {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify({ pos: pos, dir: dir }));
    } catch (e) { /* storage unavailable (e.g. private browsing) - ignore */ }
  }

  (function restoreState() {
    var saved;
    try {
      saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || 'null');
    } catch (e) {
      saved = null;
    }
    if (!saved || typeof saved.pos !== 'number') return;
    var maxPos = track.clientWidth - DOG_W;
    pos = Math.min(Math.max(saved.pos, -DOG_W), maxPos);
    dir = saved.dir === -1 ? -1 : 1;
    facingLeft = dir < 0;
  })();

  window.addEventListener('pagehide', saveState);
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) saveState();
  });

  var turnTimer = null;
  var turnFinishTimer = null;
  var sitTimer = null;
  var sitWagTimer = null;
  var blinkTimer = null;

  function rand(min, max) { return Math.floor(Math.random() * (max - min + 1)) + min; }
  function randSpeed() { return rand(26, 46) / 100; }

  function currentFrame() {
    if (state === STATE.SITTING) return sitKind === 'front' ? 'hsit' : 'sit' + WAG_SEQUENCE[wagStep];
    if (state === STATE.TURNING) return 'stand';
    return walkFrame;
  }

  function scheduleNext() {
    clearTimeout(turnTimer);
    if (state !== STATE.WALKING || hovering) return;
    // Randomly choose to sit or turn after 5-20s of walking
    var delay = rand(5000, 20000);
    turnTimer = setTimeout(function () {
      if (state !== STATE.WALKING || hovering) return;
      if (Math.random() < 0.4) turn(); else sit();
    }, delay);
  }

  // Enters the sitting pose — 'back' for the idle rest (turned away,
  // watching the page) or 'front' for the hover greeting (facing the
  // visitor, smiling). While hovering, no auto-stand timer is scheduled —
  // the dog stays put until the pointer leaves.
  function enterSitting(kind) {
    clearTimeout(turnTimer);
    clearTimeout(turnFinishTimer);
    state = STATE.SITTING;
    sitKind = kind;
    wagStep = 0;
    paint(currentFrame());
    clearInterval(sitWagTimer);
    if (kind === 'back') {
      sitWagTimer = setInterval(function () {
        wagStep = (wagStep + 1) % WAG_SEQUENCE.length;
        paint(currentFrame());
      }, 180);
    }
    clearTimeout(sitTimer);
    if (!hovering) {
      sitTimer = setTimeout(function () {
        if (state === STATE.SITTING) stand();
      }, rand(3000, 8000));
    }
  }

  function sit() {
    if (state !== STATE.WALKING) return;
    enterSitting('back');
  }

  function stand() {
    if (state !== STATE.SITTING) return;
    clearInterval(sitWagTimer);
    state = STATE.WALKING;
    speed = randSpeed();
    paint(currentFrame());
    if (!hovering) scheduleNext();
  }

  function turn() {
    if (state !== STATE.WALKING) return;
    state = STATE.TURNING;
    paint(currentFrame());
    clearTimeout(turnFinishTimer);
    turnFinishTimer = setTimeout(function () {
      if (state !== STATE.TURNING) return;
      dir *= -1;
      facingLeft = dir < 0;
      speed = randSpeed();
      state = STATE.WALKING;
      paint(currentFrame());
      scheduleNext();
    }, 500);
  }

  // ---------------------------------------------------------------------
  // Hover: stop and sit facing the visitor (smiling) while the pointer is
  // over the dog; resume wandering shortly after it leaves.
  // ---------------------------------------------------------------------
  wrap.addEventListener('mouseenter', function () {
    hovering = true;
    if (speech) speech.classList.add('visible');
    clearTimeout(sitTimer);
    if (state !== STATE.SITTING || sitKind !== 'front') enterSitting('front');
  });
  wrap.addEventListener('mouseleave', function () {
    hovering = false;
    if (speech) speech.classList.remove('visible');
    if (state === STATE.SITTING) {
      clearTimeout(sitTimer);
      sitTimer = setTimeout(function () {
        if (state === STATE.SITTING) stand();
      }, rand(500, 1200));
    }
  });

  function scheduleBlink() {
    clearTimeout(blinkTimer);
    blinkTimer = setTimeout(function () {
      blinking = true;
      paint(currentFrame());
      setTimeout(function () {
        blinking = false;
        paint(currentFrame());
        scheduleBlink();
      }, 140);
    }, rand(2500, 6000));
  }

  function tick(t) {
    if (state === STATE.WALKING) {
      pos += speed * dir;
      var maxPos = track.clientWidth - DOG_W;
      if (pos > maxPos) { pos = maxPos; turn(); }
      if (pos < -DOG_W) { pos = -DOG_W; turn(); }
      wrap.style.left = pos + 'px';

      if (lastWalkToggle === null || t - lastWalkToggle > 220) {
        walkFrame = walkFrame === 'walkA' ? 'walkB' : 'walkA';
        lastWalkToggle = t;
        paint(currentFrame());
      }

      if (lastSave === null || t - lastSave > 1000) {
        saveState();
        lastSave = t;
      }
    }
    requestAnimationFrame(tick);
  }

  paint(currentFrame());
  scheduleNext();
  scheduleBlink();
  requestAnimationFrame(tick);
})();
