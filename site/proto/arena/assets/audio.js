export function createAudio(onState) {
  const AC = window.AudioContext || window.webkitAudioContext;
  const noop = () => {};
  if (!AC) return { start: noop, active: () => false, setMuted: noop, blip: noop, hover: noop, open: noop, close: noop, coin: noop, success: noop, step: noop, jump: noop, whoosh: noop, speak: noop, error: noop, dispose: noop };
  const ctx = new AC();
  const master = ctx.createGain(); master.gain.value = 0.8; master.connect(ctx.destination);
  const sfx = ctx.createGain(); sfx.gain.value = 0.62; sfx.connect(master);
  const AMB = 0.294;  // the bed's resting level (0.42 until 2026-12-10, cut 30% on the owner's call) — see startAmbient
  const amb = ctx.createGain(); amb.gain.value = 0; amb.connect(master);
  /* ── getting the context to actually run ───────────────────────────────
     Three things silence Web Audio that have nothing to do with this file,
     and all three used to fail without a word:

     1. iOS routes Web Audio through the RINGER channel, so the hardware
        silent switch mutes the whole arena. Playing one silent <audio>
        element moves the page to the media session, which the switch does
        not touch. iOS 16.4+ has navigator.audioSession for the same job and
        is tried first.
     2. A cross-origin iframe (the published artifact is one) only gets to
        play if the embedder delegates `allow="autoplay"`. A gesture inside
        the frame may or may not be enough, and a later gesture sometimes
        succeeds where the first did not — so resume is retried on every
        gesture until the context runs.
     3. Some browsers resume ASYNCHRONOUSLY, so the state right after the
        click is still "suspended" and flips a moment later.

     `onState` is how the page finds out, instead of the arena being quietly
     mute with a pill that claims the sound is on. */
  let keeper = null;
  function unlockMedia() {
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}
    if (keeper) { keeper.play().catch(() => {}); return; }
    try {
      /* Half a second of silence, built here rather than pasted in as base64
         so there is nothing opaque in the bundle. Not a few milliseconds: a
         very short loop leaves audible gaps between iterations as far as the
         audio session is concerned, and some iOS builds let the session lapse
         back to the ringer channel in them — which is the exact thing this
         element exists to prevent. */
      const n = 22050, buf = new ArrayBuffer(44 + n * 2), v = new DataView(buf);
      const str = (o, t) => { for (let i = 0; i < t.length; i++) v.setUint8(o + i, t.charCodeAt(i)); };
      str(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); str(8, 'WAVE'); str(12, 'fmt ');
      v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
      v.setUint32(24, 44100, true); v.setUint32(28, 88200, true);
      v.setUint16(32, 2, true); v.setUint16(34, 16, true);
      str(36, 'data'); v.setUint32(40, n * 2, true);
      keeper = new Audio(URL.createObjectURL(new Blob([buf], { type: 'audio/wav' })));
      keeper.loop = true; keeper.playsInline = true; keeper.volume = 0.001;
      keeper.play().catch(() => {});
    } catch (e) { /* no media element: the context may still run on its own */ }
  }
  let armed = false;
  const tell = () => { try { onState && onState(ctx.state === 'running'); } catch (e) {} };
  function wake() {
    unlockMedia();
    ctx.resume().then(tell, tell);
    setTimeout(tell, 300);
  }
  function arm() {
    if (armed) return; armed = true;
    const again = () => { if (ctx.state !== 'running') wake(); else tell(); };
    ['pointerdown', 'touchend', 'keydown'].forEach((e) =>
      addEventListener(e, again, { passive: true }));
    document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); });
  }

  const nbuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
  { const d = nbuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }

  function tone(freq, dur, { type = 'square', vol = 0.15, slide = 0, delay = 0, attack = 0.005, dest = sfx } = {}) {
    const t = ctx.currentTime + delay, o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq * slide), t + dur);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + attack); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(dest); o.start(t); o.stop(t + dur + 0.05);
  }
  function noise(dur, { vol = 0.2, freq = 1000, q = 1, delay = 0, type = 'bandpass', sweep = 0 } = {}) {
    const t = ctx.currentTime + delay, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = nbuf; f.type = type; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
    if (sweep) f.frequency.exponentialRampToValueAtTime(freq * sweep, t + dur);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + Math.min(0.05, dur / 3)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(f); f.connect(g); g.connect(sfx); s.start(t, Math.random()); s.stop(t + dur + 0.05);
  }

  let started = false, beatTimer = 0;
  /* ── the bed ───────────────────────────────────────────────────────────
     Quiet, continuous, and it moves ON rather than round. What this replaced
     was a 122 BPM arena track with a kick, a snare, hats and a square arp —
     music that hurries somebody who is reading prices, which is the one thing
     a shop should never do. Retail audio works the other way round: a tempo
     under the resting pulse slows the walk and lengthens the visit, and a
     consonant harmony with nothing percussive in it leaves the attention on
     the screen.

     ⚠ NOTHING HERE RETRIGGERS AND NOTHING HERE LOOPS, and both are the point.

     Continuous: every oscillator — the drone and both chord stacks — starts
     once and runs for the session. A chord change is the SILENT stack being
     retuned and then crossfaded in, equal-power, over eight seconds. So there
     is no note to hear beginning, no bar line and no loop point; a seam is an
     event, and an event is something to look up at.

     Moving on: six chords, each held for a DIFFERENT length (24–38s, and no
     two of those share a factor), while the bell figure rotates on a period
     of four chords, the bell itself repeats every 9.3s and the filter breathes
     every 53s. Four periods that do not divide into each other, so the
     combination does not come back round for well over an hour — long enough
     that nobody shopping will hear the same minute twice. The chords are all
     in F and share two or three notes with their neighbours, so what a change
     actually moves is one or two voices.

     It stays SYNTHESISED rather than a music file for the same reason the rest
     of the arena is generated — a licensed track is somebody's, and an
     unlicensed one on a paid experiment is the publisher-logo problem again. */
  /* Duck the bed under a line, the way a radio bed drops under a voice. To a
     fifth rather than to silence: a hole where the room tone was is more
     noticeable than the music itself, and it draws attention to the edit
     instead of to what is being said. The ramps are asymmetric on purpose —
     down fast enough to be out of the way before the first syllable, back
     slowly enough that the return is not an event of its own.
     cancelScheduledValues makes a second line during the first re-duck
     cleanly rather than fight the ramp back up. */
  function duckFor(secs) {
    const now = ctx.currentTime, hold = Math.max(0.3, secs);
    amb.gain.cancelScheduledValues(now);
    amb.gain.setValueAtTime(amb.gain.value, now);
    amb.gain.linearRampToValueAtTime(AMB * 0.2, now + 0.09);
    amb.gain.setValueAtTime(AMB * 0.2, now + hold);
    amb.gain.linearRampToValueAtTime(AMB, now + hold + 0.8);
  }

  function startAmbient() {
    const bus = ctx.createGain(); bus.gain.value = 0.9; bus.connect(amb);
    const mtof = m => 440 * Math.pow(2, (m - 69) / 12);

    const droneF = ctx.createBiquadFilter(); droneF.type = 'lowpass'; droneF.frequency.value = 260; droneF.Q.value = 0.4; droneF.connect(bus);
    const padF = ctx.createBiquadFilter(); padF.type = 'lowpass'; padF.frequency.value = 720; padF.Q.value = 0.5; padF.connect(bus);
    const belF = ctx.createBiquadFilter(); belF.type = 'lowpass'; belF.frequency.value = 2200; belF.connect(bus);
    // the bell is mostly its own echo, which is what keeps three notes from
    // reading as a phrase
    const dl = ctx.createDelay(3); dl.delayTime.value = 1.41;
    const fb = ctx.createGain(); fb.gain.value = 0.44;
    const wet = ctx.createGain(); wet.gain.value = 0.34;
    belF.connect(dl); dl.connect(fb); fb.connect(dl); dl.connect(wet); wet.connect(bus);
    // 53 seconds, which divides into none of the periods below
    const flfo = ctx.createOscillator(), flg = ctx.createGain();
    flfo.frequency.value = 1 / 53; flg.gain.value = 190;
    flfo.connect(flg); flg.connect(padF.frequency); flfo.start();

    // room tone: the arena is a room, and silence under the pad reads as a
    // dropped stream rather than as calm
    const air = ctx.createBufferSource(); air.buffer = nbuf; air.loop = true;
    const af = ctx.createBiquadFilter(); af.type = 'lowpass'; af.frequency.value = 380; af.Q.value = 0.4;
    const ag = ctx.createGain(); ag.gain.value = 0.010;
    air.connect(af); af.connect(ag); ag.connect(amb); air.start();

    /* The pedal is F and its fifth, held for the session. It is what lets the
       chords move without any of them ever sounding wrong: all six sit in F,
       so the pedal is a common tone throughout and there is no modulation to
       get right. */
    [[29, 'sine', 0.085], [41, 'sine', 0.040], [48, 'triangle', 0.016]].forEach(([n, type, vol], k) => {
      const o = ctx.createOscillator(); o.type = type; o.frequency.value = mtof(n); o.detune.value = (k - 1) * 5;
      const g = ctx.createGain(); g.gain.value = 0;
      g.gain.setTargetAtTime(vol, ctx.currentTime, 4);
      o.connect(g); g.connect(droneF); o.start();
    });

    //            Fmaj9          Dm9            Bbmaj7         Gm7            Am7            C9
    const CHORDS = [[53, 57, 60, 64], [50, 53, 57, 60], [53, 57, 58, 62], [50, 53, 55, 58], [52, 55, 57, 60], [48, 53, 55, 62]];
    const HOLD = [26, 34, 29, 38, 31, 24];   // seconds, deliberately uneven
    const XF = 8;                            // the crossfade itself

    // two stacks, both running the whole time; one sounds while the other is
    // retuned in silence
    const stacks = [0, 1].map(() => {
      const g = ctx.createGain(); g.gain.value = 0; g.connect(padF);
      const osc = [];
      for (let v = 0; v < 4; v++) for (const d of [-6, 6]) {
        const o = ctx.createOscillator(); o.type = 'sawtooth'; o.detune.value = d; o.frequency.value = mtof(60);
        const vg = ctx.createGain(); vg.gain.value = 0.012;
        o.connect(vg); vg.connect(g); o.start();
        osc.push(o);
      }
      return { g, osc };
    });
    const tune = (st, ch) => ch.forEach((n, v) => {
      st.osc[v * 2].frequency.value = mtof(n);
      st.osc[v * 2 + 1].frequency.value = mtof(n);
    });
    // equal power, so the pad neither dips nor swells across a change — a
    // linear pair of ramps loses ~3 dB in the middle of one, which is audible
    // as a breath and reads as a transition
    const CURVE = 65;
    const fade = (param, t, up) => {
      const c = new Float32Array(CURVE);
      for (let i = 0; i < CURVE; i++) {
        const x = (i / (CURVE - 1)) * Math.PI / 2;
        c[i] = up ? Math.sin(x) : Math.cos(x);
      }
      param.cancelScheduledValues(t);
      param.setValueCurveAtTime(c, t, XF);
    };

    let live = 0, idx = 0;
    tune(stacks[0], CHORDS[0]);
    fade(stacks[0].g.gain, ctx.currentTime + 0.05, true);
    let chordAt = ctx.currentTime + HOLD[0];

    /* The bell is three notes on DEGREES of whatever chord is sounding, so a
       figure is consonant under all six and the two layers never have to know
       about each other. Four figures, swapped every four chords. */
    const FIGS = [
      [[0, 2, 0.020], [2.6, 0, 0.016], [4.8, 3, 0.012]],
      [[0, 3, 0.018], [3.4, 1, 0.015], [6.1, 2, 0.011]],
      [[0, 0, 0.019], [1.9, 3, 0.013], [5.2, 1, 0.014]],
      [[0, 1, 0.017], [4.1, 2, 0.014], [6.8, 0, 0.011]],
    ];
    const BELL = 9.3;
    let bellAt = ctx.currentTime + 2;

    beatTimer = setInterval(() => {
      const now = ctx.currentTime;
      if (chordAt < now - 2) chordAt = now;
      if (bellAt < now - 2) bellAt = now;

      // the next chord: retune the silent stack, then swap them
      if (chordAt < now + 1.5) {
        const nxt = (live + 1) % 2;
        idx = (idx + 1) % CHORDS.length;
        tune(stacks[nxt], CHORDS[idx]);
        fade(stacks[nxt].g.gain, chordAt, true);
        fade(stacks[live].g.gain, chordAt, false);
        live = nxt;
        chordAt += HOLD[idx];
      }

      if (bellAt < now + 1.5) {
        const ch = CHORDS[idx], fig = FIGS[Math.floor(idx / 4 + idx) % FIGS.length];
        fig.forEach(([at, deg, vol]) => {
          const t = bellAt + at;
          const o = ctx.createOscillator(), g = ctx.createGain();
          o.type = 'triangle'; o.frequency.value = mtof(ch[deg] + 12);
          g.gain.setValueAtTime(0.0001, t);
          g.gain.linearRampToValueAtTime(vol, t + 0.03);
          g.gain.exponentialRampToValueAtTime(0.0001, t + 2.4);
          o.connect(g); g.connect(belF); o.start(t); o.stop(t + 2.5);
        });
        bellAt += BELL;
      }
    }, 250);

    // 10 seconds to fade in, and it settles low: this plays under every
    // reading on the page, so it is a room rather than a track. 0.42 measures
    // about -34 dBFS RMS at the master, a few dB under where the old track sat
    // and a long way under the effects.
    amb.gain.setValueAtTime(0.0001, ctx.currentTime);
    amb.gain.linearRampToValueAtTime(AMB, ctx.currentTime + 10);
  }

  return {
    start() { wake(); arm(); if (!started) { started = true; startAmbient(); } },
    active() { return ctx.state === 'running'; },
    setMuted(m) { master.gain.setTargetAtTime(m ? 0 : 0.8, ctx.currentTime, 0.05); },
    blip() { tone(880, 0.07, { type: 'triangle', vol: 0.05 }); },
    hover() { tone(660, 0.08, { type: 'triangle', vol: 0.1 }); tone(990, 0.1, { type: 'triangle', vol: 0.08, delay: 0.05 }); },
    open() { tone(392, 0.14, { type: 'triangle', vol: 0.16, slide: 2 }); tone(784, 0.12, { type: 'square', vol: 0.05, delay: 0.08 }); },
    close() { tone(620, 0.14, { type: 'triangle', vol: 0.1, slide: 0.6 }); },
    coin() { tone(988, 0.08, { vol: 0.1 }); tone(1319, 0.3, { vol: 0.1, delay: 0.08 }); },
    success() { [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, 0.22, { type: 'square', vol: 0.08, delay: i * 0.08 })); noise(0.6, { vol: 0.08, freq: 5000, type: 'highpass', delay: 0.3 }); },
    step() { noise(0.06, { vol: 0.05, freq: 150 + Math.random() * 70, type: 'lowpass', q: 2 }); },
    jump() { tone(280, 0.2, { vol: 0.07, slide: 2.4 }); },
    /* Dialogue beeps: one short chirp per word, which is how a game with no
       voice track has always done this. A triangle chirp is the same
       instrument as the rest of this file.

       ⚠ The browser's `speechSynthesis` was BUILT AND REMOVED (2026-12-09).
       It worked — a chosen voice, ducked bed, mute cancelling the utterance
       by hand since it is not on this graph — and it still sounded bad, which
       is the one thing that cannot be fixed from this side: the voice is
       whatever the visitor's machine has, and on the machine it was judged on
       it was not good enough to put in front of a customer. Do not re-propose
       it. A real voice here means recorded lines, and recorded lines mean
       somebody's licensed voice talent, which is a business decision and a
       per-game asset rather than a code change.

       The contour falls at the end because the line is a statement; the
       wobble is a fixed pattern rather than random so the same sentence
       sounds the same twice, and the timing drifts a few milliseconds per
       syllable so it reads as speech instead of a metronome. */
    speak(text) {
      const words = String(text || "").trim().split(/\s+/).filter(Boolean).length;
      const n = Math.max(3, Math.min(7, words));
      const STEP = [0, 4, 2, 5, 3, -1, -4];
      const SKEW = [0, 0.012, -0.008, 0.016, 0.004, -0.01, 0.008];
      let t = 0;
      for (let i = 0; i < n; i++) {
        const k = i === n - 1 ? -5 : STEP[i % STEP.length];
        /* ⚠ These were 0.07, which measured 0.041 peak at the master against
           a bed that peaks at 0.043 — the same level as the music, in the
           same register as its bell, for 50 ms. The line was being played and
           was simply not audible as anything; the first report was "I just
           hear the relaxing song". A voice has to sit clearly ON TOP of its
           bed, not in it. 0.24 lands near 0.12 at the master: about 9 dB over
           the bed at rest and 20 dB over it ducked. They are longer too, with
           a gentler decay — most of a 50 ms exponential's energy is in its
           first 15 ms, which reads as a tick rather than a syllable. */
        tone(470 * Math.pow(2, k / 12), 0.09, {
          type: 'triangle', vol: i === n - 1 ? 0.28 : 0.24,
          delay: t, attack: 0.006,
        });
        t += 0.095 + SKEW[i % SKEW.length];
      }
      duckFor(t + 0.2);
    },
    whoosh() { noise(1.1, { vol: 0.22, freq: 300, sweep: 8, q: 1.5 }); },
    error() { tone(196, 0.2, { type: 'triangle', vol: 0.09 }); tone(147, 0.26, { type: 'triangle', vol: 0.08, delay: 0.1 }); },
    dispose() { clearInterval(beatTimer); try { ctx.close(); } catch (e) {} },
  };
}
