(() => {
    // Ambient music, made while it plays: slow pad chords in F major and a glass mallet now and then, in a long room.
    // It knows nothing of pages: give it any AudioContext (or OfflineAudioContext) and a node to play into.
    class AmbientMusic {
        static DEFAULTS = {
            // Gain of the whole mix: at 1, it is about -22 dBFS RMS with peaks at about -9 dBFS.
            level:          1,
            // In seconds: how far ahead notes are scheduled. schedule() must be called more often than this.
            lookahead:      1,
            // In seconds: how long one chord lasts, chosen at random for each chord.
            chordLengths:   [10, 12, 14],
            padAttack:      4,
            padRelease:     6,
            // In seconds: the time from one mallet note to the next, between the first and the second number,
            // when the visitor is idle and when they are busy.
            idleGap:        [3, 7],
            busyGap:        [0.7, 2],
            malletDecay:    3,
            // In Hz: the pads are lowpassed, brighter as the visitor is busier.
            idleCutoff:     900,
            busyCutoff:     2400,
            reverbTime:     3,
            echoTime:       0.75,
            echoFeedback:   0.35
        };
        // The chords as MIDI notes, all in F major: a bass note, the pad voicing above it, and the chords that may follow.
        // Every chord is a seventh or ninth without its root in the pad, so that any two of them share notes and glide into each other.
        static CHORDS = {
            'F':  { bass: 41, pad: [57, 60, 64, 67], next: ['Dm', 'Bb', 'Gm', 'Am'] },
            'Dm': { bass: 38, pad: [53, 57, 60, 64], next: ['Bb', 'Gm', 'F'] },
            'Bb': { bass: 34, pad: [57, 60, 62, 65], next: ['F', 'Gm', 'C', 'Dm'] },
            'Gm': { bass: 43, pad: [53, 57, 58, 62], next: ['C', 'Bb', 'F'] },
            'C':  { bass: 36, pad: [58, 62, 65, 67], next: ['F', 'Dm', 'Bb'] },
            'Am': { bass: 45, pad: [55, 60, 64, 67], next: ['Dm', 'Bb'] }
        };
        static FIRST_CHORD = 'F';
        // The F major pentatonic scale (F, G, A, C, D) as pitch classes: the mallet plays these and the notes of the chord.
        static PENTATONIC = [5, 7, 9, 0, 2];
        static MALLET_RANGE = [72, 93];
        // The modes of the glass mallet of the UI sounds (tools/sounds/palette.py): frequency ratio, amplitude, decay ratio.
        static MALLET_MODES = [[1, 1, 1], [4, 0.2, 0.32], [10, 0.05, 0.12]];
        static PAD_DETUNE = 5;

        constructor(context, destination, options = {}) {
            this.options = { ...AmbientMusic.DEFAULTS, ...options };
            this.context = context;
            this.activity = 0;
            this.chord = null;
            this.chordTime = -Infinity;
            this.nextChordTime = Infinity;
            this.nextNoteTime = Infinity;
            this.lastNote = null;
            this.voices = [];
            this.build(destination);
        }

        build(destination) {
            const context = this.context;
            const options = this.options;
            this.output = context.createGain();
            this.output.gain.value = options.level;
            this.output.connect(destination);

            this.reverb = context.createConvolver();
            this.reverb.buffer = AmbientMusic.impulse(context, options.reverbTime);
            this.reverb.connect(this.output);

            this.pads = context.createBiquadFilter();
            this.pads.type = 'lowpass';
            this.pads.Q.value = -3.01;
            this.pads.frequency.value = options.idleCutoff;
            this.pads.connect(this.output);
            this.pads.connect(AmbientMusic.send(context, 0.45, this.reverb));

            this.bass = context.createGain();
            this.bass.connect(this.output);

            this.mallets = context.createGain();
            this.mallets.gain.value = 0.5;
            this.mallets.connect(this.output);
            this.mallets.connect(AmbientMusic.send(context, 0.9, this.reverb));

            // An echo for the mallets, darker with each repeat.
            this.echo = context.createDelay(2);
            this.echo.delayTime.value = options.echoTime;
            const tone = context.createBiquadFilter();
            tone.type = 'lowpass';
            tone.frequency.value = 2500;
            const feedback = AmbientMusic.send(context, options.echoFeedback, this.echo);
            this.mallets.connect(AmbientMusic.send(context, 0.3, this.echo));
            this.echo.connect(tone);
            tone.connect(feedback);
            tone.connect(this.output);
            tone.connect(AmbientMusic.send(context, 0.5, this.reverb));
        }

        // Starts the music at TIME (in the time of the context).
        start(time = this.context.currentTime) {
            this.nextChordTime = time;
            this.nextNoteTime = time + this.options.padAttack;
            this.schedule(time + this.options.lookahead);
        }

        // Schedules every chord and note that starts before UNTIL (by default, the lookahead from now).
        schedule(until = this.context.currentTime + this.options.lookahead) {
            // After a stall of the main thread, what is overdue starts now, once, instead of all at once in a burst.
            const now = this.context.currentTime;
            this.nextChordTime = Math.max(this.nextChordTime, now);
            this.nextNoteTime = Math.max(this.nextNoteTime, now);
            while (this.nextChordTime < until) {
                const time = this.nextChordTime;
                this.playChord(this.pickChord(), time);
                this.nextChordTime = time + AmbientMusic.pick(this.options.chordLengths);
            }
            while (this.nextNoteTime < until) {
                const time = this.nextNoteTime;
                this.strike(this.pickNote(), time, 0.5 + Math.random() * 0.4);
                const gap = this.lerp(this.options.idleGap, this.options.busyGap);
                this.nextNoteTime = time + gap[0] + Math.random() * (gap[1] - gap[0]);
            }
            this.voices = this.voices.filter(voice => voice.end > this.context.currentTime);
        }

        // Sets how busy the visitor is, from 0 (idle) to 1: busier is brighter, with more notes.
        setActivity(activity, time = this.context.currentTime) {
            this.activity = Math.min(Math.max(activity, 0), 1);
            const [idle, busy] = [this.options.idleCutoff, this.options.busyCutoff];
            // Exponential between the two, so that it sounds even.
            this.pads.frequency.setTargetAtTime(idle * (busy / idle) ** this.activity, time, 1.5);
        }

        // Moves to the next chord soon (such as for a new page), unless the current one has only just begun.
        advance(time = this.context.currentTime) {
            if (time - this.chordTime < this.options.padAttack) return;
            this.nextChordTime = Math.min(this.nextChordTime, time + 0.5);
        }

        // Stops every sound at once, and disconnects the music from its destination.
        stop() {
            const now = this.context.currentTime;
            for (const voice of this.voices) {
                for (const oscillator of voice.oscillators) oscillator.stop(now);
            }
            this.voices = [];
            this.nextChordTime = Infinity;
            this.nextNoteTime = Infinity;
            this.output.disconnect();
        }

        // Music
        pickChord() {
            const next = this.chord ? AmbientMusic.CHORDS[this.chord].next : [AmbientMusic.FIRST_CHORD];
            this.chord = AmbientMusic.pick(next);
            return AmbientMusic.CHORDS[this.chord];
        }

        // A note for the mallet: a note of the chord (more likely) or of the pentatonic scale, near the last one.
        pickNote() {
            const chord = AmbientMusic.CHORDS[this.chord ?? AmbientMusic.FIRST_CHORD];
            const tones = new Set(chord.pad.map(note => note % 12));
            const [low, high] = AmbientMusic.MALLET_RANGE;
            const candidates = [];
            for (let note = low; note <= high; note++) {
                const chordTone = tones.has(note % 12);
                if (!chordTone && !AmbientMusic.PENTATONIC.includes(note % 12)) continue;
                if (note === this.lastNote) continue;
                const distance = this.lastNote === null ? 0 : Math.abs(note - this.lastNote);
                candidates.push([note, (chordTone ? 3 : 1) / (1 + distance / 4)]);
            }
            this.lastNote = AmbientMusic.weighted(candidates);
            return this.lastNote;
        }

        playChord(chord, time) {
            const { padAttack, padRelease } = this.options;
            for (const voice of this.voices) {
                if (voice.kind === 'pad') this.release(voice, time, padRelease);
            }
            chord.pad.forEach((note, index) => {
                // Spread across the stereo field, low notes nearer the middle.
                const pan = (index % 2 === 0 ? -1 : 1) * (0.2 + 0.1 * index);
                this.voices.push(this.pad(note, time, padAttack, 0.05, pan));
            });
            this.voices.push(this.pad(chord.bass, time, padAttack, 0.09, 0, 'sine', this.bass));
            this.chordTime = time;
        }

        // A held note of two detuned oscillators, released by the next chord.
        pad(note, time, attack, level, pan, type = 'triangle', bus = this.pads) {
            const context = this.context;
            const gain = context.createGain();
            gain.gain.setValueAtTime(0, time);
            gain.gain.setTargetAtTime(level, time, attack / 3);
            const panner = context.createStereoPanner();
            panner.pan.value = pan;
            gain.connect(panner).connect(bus);
            const oscillators = [-1, 1].map(direction => {
                const oscillator = context.createOscillator();
                oscillator.type = type;
                oscillator.frequency.value = AmbientMusic.frequency(note);
                oscillator.detune.value = direction * AmbientMusic.PAD_DETUNE;
                oscillator.connect(gain);
                oscillator.start(time);
                return oscillator;
            });
            return { kind: 'pad', gain, oscillators, end: Infinity };
        }

        release(voice, time, release) {
            voice.gain.gain.setTargetAtTime(0, time, release / 5);
            voice.end = time + release;
            for (const oscillator of voice.oscillators) oscillator.stop(voice.end);
        }

        // A struck glass bar: a few sine modes, each decaying on its own.
        strike(note, time, velocity) {
            const context = this.context;
            const frequency = AmbientMusic.frequency(note);
            const decay = this.options.malletDecay;
            const panner = context.createStereoPanner();
            panner.pan.value = (Math.random() * 2 - 1) * 0.6;
            panner.connect(this.mallets);
            const oscillators = [];
            let end = time;
            for (const [ratio, amplitude, decayRatio] of AmbientMusic.MALLET_MODES) {
                if (frequency * ratio > context.sampleRate * 0.45) continue;
                const length = decay * decayRatio;
                const oscillator = context.createOscillator();
                oscillator.frequency.value = frequency * ratio;
                const gain = context.createGain();
                gain.gain.setValueAtTime(0, time);
                gain.gain.linearRampToValueAtTime(amplitude * velocity * 0.25, time + 0.004);
                // A time constant of a sixth of the length: about -50 dB when it stops.
                gain.gain.setTargetAtTime(0, time + 0.004, length / 6);
                oscillator.connect(gain).connect(panner);
                oscillator.start(time);
                oscillator.stop(time + length);
                oscillators.push(oscillator);
                end = Math.max(end, time + length);
            }
            this.voices.push({ kind: 'mallet', oscillators, end });
        }

        lerp([idleLow, idleHigh], [busyLow, busyHigh]) {
            const t = this.activity;
            return [idleLow + (busyLow - idleLow) * t, idleHigh + (busyHigh - idleHigh) * t];
        }

        // Helpers
        static frequency(note) {
            return 440 * 2 ** ((note - 69) / 12);
        }

        static pick(items) {
            return items[Math.floor(Math.random() * items.length)];
        }

        // Picks from [item, weight] pairs.
        static weighted(pairs) {
            let rest = Math.random() * pairs.reduce((sum, [, weight]) => sum + weight, 0);
            for (const [item, weight] of pairs) {
                rest -= weight;
                if (rest < 0) return item;
            }
            return pairs[pairs.length - 1][0];
        }

        static send(context, level, destination) {
            const gain = context.createGain();
            gain.gain.value = level;
            gain.connect(destination);
            return gain;
        }

        // A stereo impulse response of a large, soft room: decaying noise that grows darker as it fades.
        static impulse(context, seconds) {
            const rate = context.sampleRate;
            const length = Math.ceil(rate * seconds);
            const buffer = context.createBuffer(2, length, rate);
            for (let channel = 0; channel < 2; channel++) {
                const data = buffer.getChannelData(channel);
                let low = 0;
                for (let i = 0; i < length; i++) {
                    const t = i / rate;
                    // -60 dB at the end; the one-pole lowpass closes from 1 to 0.05 over the length.
                    const smoothing = 1 - 0.95 * (i / length);
                    low += smoothing * ((Math.random() * 2 - 1) - low);
                    data[i] = low * 10 ** (-3 * t / seconds);
                }
                // A soft onset, so that it does not click.
                for (let i = 0; i < Math.min(length, rate * 0.01); i++) data[i] *= i / (rate * 0.01);
            }
            return buffer;
        }
    }

    // Plays AmbientMusic on every page while the visitor is there, like the background music of a game console's menu.
    class Ambient {
        static DEFAULTS = {
            // On until the visitor turns it off; the choice is saved. Browsers let it start only on the first click or key press.
            enabled:          true,
            volume:           1,
            storageKey:       'nercone-ambient',
            volumeStorageKey: 'nercone-ambient-volume',
            triggerAttribute: 'data-ambient-trigger',
            volumeAttribute:  'data-ambient-volume',
            music:            {},
            // In seconds.
            fadeIn:           4,
            fadeOut:          0.6,
            // In milliseconds: how often notes are scheduled. Must be well under the lookahead of the music.
            interval:         250,
            // How much each kind of activity adds to how busy the visitor is (from 0 to 1), and the time constant,
            // in seconds, with which it falls back to 0.
            activity:         { click: 0.12, key: 0.03, scroll: 0.015 },
            activityDecay:    15,
            darkLowpass:      3500,
            darkGain:         0.85
        };
        // Events that let a page start audio (user activation): see the HTML standard, "activation triggering input event".
        static GESTURES = ['pointerdown', 'pointerup', 'keydown', 'touchend', 'click'];

        constructor(options = {}) {
            this.options = { ...Ambient.DEFAULTS, ...options };
            this.enabled = this.options.enabled;
            this.volume = this.options.volume;
            this.context = null;
            this.music = null;
            this.master = null;
            this.fader = null;
            this.filter = null;
            this.timer = null;
            this.playing = false;
            // Whether it has played on this page load: until then, the music is on but silent, and the header button shows it as off.
            this.started = false;
            this.suspendTimer = null;
            this.activity = 0;
            this.activityTime = performance.now();
            this.lastScroll = -Infinity;
            // Audio and video elements of the page that are playing: the music is silent while there are any.
            this.media = new Set();
            this.abortController = null;
        }

        // Lifecycle
        init() {
            if (this.abortController) return;
            this.abortController = new AbortController();
            const signal = this.abortController.signal;
            const passive = { capture: true, passive: true, signal };
            for (const type of Ambient.GESTURES) document.addEventListener(type, this.onGesture, passive);
            document.addEventListener('click',            this.onClick,      { signal });
            document.addEventListener('change',           this.onChange,     { passive: true, signal });
            document.addEventListener('input',            this.onInput,      { passive: true, signal });
            window.addEventListener('storage',            this.onStorage,    { passive: true, signal });
            document.addEventListener('scroll',           this.onScroll,     passive);
            document.addEventListener('visibilitychange', this.update,       { passive: true, signal });
            document.addEventListener('play',             this.onMediaPlay,  passive);
            for (const type of ['pause', 'ended', 'emptied']) document.addEventListener(type, this.onMediaStop, passive);

            const enabled = this.load(this.options.storageKey);
            if (enabled === 'on' || enabled === 'off') this.enabled = enabled === 'on';
            const volume = window.nercone.Numbers.parse(this.load(this.options.volumeStorageKey), null);
            if (volume !== null) this.volume = window.nercone.Numbers.clamp(volume, 0, 1);
            this.sync();
        }

        cleanup() {}

        // A new page: the music goes on, and moves to its next chord.
        reinit() {
            this.init();
            for (const element of this.media) {
                if (!element.isConnected || element.paused) this.media.delete(element);
            }
            this.sync();
            this.update();
            if (this.playing) this.music.advance();
        }

        destroy() {
            this.abortController?.abort();
            this.abortController = null;
            clearInterval(this.timer);
            this.timer = null;
            clearTimeout(this.suspendTimer);
            this.suspendTimer = null;
            this.music?.stop();
            this.music = null;
            this.context?.close();
            this.context = null;
            this.playing = false;
            this.started = false;
            this.media.clear();
        }

        // Events
        onGesture = (event) => {
            if (event.type === 'click') this.addActivity(this.options.activity.click);
            else if (event.type === 'keydown') this.addActivity(this.options.activity.key);
            // A gesture on a switch of the music is left to it: starting here, before its click, would make a toggle turn it off.
            const target = event.target;
            if (target instanceof Element && target.closest(`[${this.options.triggerAttribute}]`)) return;
            if (this.enabled) this.start();
        };

        // Buttons. Checkboxes and radio buttons are handled on change, which arrow keys fire as well.
        onClick = (event) => {
            const target = event.target;
            if (!(target instanceof Element)) return;
            const trigger = target.closest(`[${this.options.triggerAttribute}]`);
            if (trigger && !(trigger instanceof HTMLInputElement)) this.onTrigger(trigger);
        };

        onChange = (event) => {
            const input = event.target;
            if (input instanceof HTMLInputElement && input.hasAttribute(this.options.triggerAttribute)) this.onTrigger(input);
        };

        // Another tab of the site changed the choice or the volume.
        onStorage = (event) => {
            if (event.key === this.options.storageKey && (event.newValue === 'on' || event.newValue === 'off')) {
                this.set(event.newValue === 'on', { save: false, gesture: false });
            } else if (event.key === this.options.volumeStorageKey) {
                const volume = window.nercone.Numbers.parse(event.newValue, null);
                if (volume !== null) this.setVolume(volume, { save: false });
            }
        };

        onInput = (event) => {
            const input = event.target;
            if (!(input instanceof HTMLInputElement) || input.type !== 'range') return;
            if (input.hasAttribute(this.options.volumeAttribute)) this.setVolume(Ambient.ratioOf(input));
        };

        onScroll = () => {
            // Scroll events come many times a frame on some devices.
            const now = performance.now();
            if (now - this.lastScroll < 100) return;
            this.lastScroll = now;
            this.addActivity(this.options.activity.scroll);
        };

        onMediaPlay = (event) => {
            if (!(event.target instanceof HTMLMediaElement)) return;
            this.media.add(event.target);
            this.update();
        };

        onMediaStop = (event) => {
            if (!(event.target instanceof HTMLMediaElement)) return;
            this.media.delete(event.target);
            this.update();
        };

        onTrigger(trigger) {
            const value = trigger.getAttribute(this.options.triggerAttribute);
            if (trigger instanceof HTMLInputElement && trigger.type === 'checkbox') this.set(trigger.checked);
            else if (trigger instanceof HTMLInputElement && trigger.type === 'radio') {
                if (trigger.checked && (value === 'on' || value === 'off')) this.set(value === 'on');
            } else if (value === 'on' || value === 'off') this.set(value === 'on');
            // A toggle follows what is heard: on but not yet started is silent, so it starts it.
            else if (value === 'toggle') this.set(!this.isAudible());
        }

        // Control
        // Whether the music is on and has started on this page (it may be paused for a while, such as in a hidden tab).
        isAudible() {
            return this.enabled && this.started;
        }

        isEnabled() {
            return this.enabled;
        }

        isPlaying() {
            return this.playing;
        }

        // GESTURE: whether this is called during a click or key press, so that the music may start at once.
        set(enabled, { save = true, gesture = true } = {}) {
            this.enabled = Boolean(enabled);
            if (save) this.save(this.options.storageKey, this.enabled ? 'on' : 'off');
            if (this.enabled && gesture) this.start();
            this.update();
            this.sync();
        }

        setVolume(volume, { save = true } = {}) {
            if (!Number.isFinite(volume)) return;
            this.volume = window.nercone.Numbers.clamp(volume, 0, 1);
            if (save) this.save(this.options.volumeStorageKey, String(this.volume));
            this.connectOutput();
            this.update();
            this.sync();
        }

        // Audio
        // Makes the audio context and the music, once. Called during a user gesture, so that the context may run.
        start() {
            if (!this.context) {
                const AudioContext = window.AudioContext ?? window.webkitAudioContext;
                if (!AudioContext) return;
                this.context = new AudioContext({ latencyHint: 'playback' });
                this.master = this.context.createGain();
                this.fader = this.context.createGain();
                this.fader.gain.value = 0;
                this.filter = this.context.createBiquadFilter();
                this.filter.type = 'lowpass';
                this.filter.Q.value = -3.01;
                this.master.connect(this.fader).connect(this.filter).connect(this.context.destination);
                this.music = new AmbientMusic(this.context, this.master, this.options.music);
                // Such as the end of an interruption on iOS (a call), or a resume() that was allowed only later.
                this.context.addEventListener('statechange', this.update);
                this.connectOutput();
            }
            if (this.context.state !== 'running') this.context.resume().catch(() => {});
            this.update();
        }

        // Plays or pauses to match the state: playing only while it is on and audible, the page is visible, and no other media is playing.
        update = () => {
            const context = this.context;
            if (!context) return;
            for (const element of this.media) {
                if (!element.isConnected || element.paused) this.media.delete(element);
            }
            const wanted = this.enabled && this.volume > 0 && document.visibilityState === 'visible' && this.media.size === 0;
            if (wanted) {
                clearTimeout(this.suspendTimer);
                this.suspendTimer = null;
                if (context.state !== 'running') {
                    if (context.state !== 'closed') context.resume().catch(() => {});
                    return;
                }
                if (this.playing) return;
                this.playing = true;
                const now = context.currentTime;
                if (this.music.nextChordTime === Infinity) this.music.start(now);
                this.fader.gain.setTargetAtTime(1, now, this.options.fadeIn / 4);
                this.timer ??= setInterval(this.tick, this.options.interval);
                this.tick();
                if (!this.started) {
                    this.started = true;
                    this.sync();
                }
            } else {
                if (this.playing) {
                    this.playing = false;
                    this.fader.gain.setTargetAtTime(0, context.currentTime, this.options.fadeOut / 4);
                } else if (this.suspendTimer !== null || context.state !== 'running') {
                    return;
                }
                // The context is suspended once the fade is over, so that nothing is computed while it is silent.
                clearTimeout(this.suspendTimer);
                this.suspendTimer = setTimeout(() => {
                    this.suspendTimer = null;
                    if (this.playing || this.context !== context) return;
                    clearInterval(this.timer);
                    this.timer = null;
                    context.suspend().catch(() => {});
                }, this.options.fadeOut * 1000 + 100);
            }
        };

        tick = () => {
            if (!this.playing || this.context?.state !== 'running') return;
            const chordTime = this.music.chordTime;
            this.music.setActivity(this.currentActivity());
            this.music.schedule();
            // The color scheme may have changed; checked once a chord, not on every tick.
            if (this.music.chordTime !== chordTime) this.connectOutput();
        };

        addActivity(amount) {
            this.activity = Math.min(this.currentActivity() + amount, 1);
            this.activityTime = performance.now();
        }

        currentActivity() {
            const elapsed = (performance.now() - this.activityTime) / 1000;
            return this.activity * Math.exp(-elapsed / this.options.activityDecay);
        }

        connectOutput() {
            if (!this.context) return;
            const dark = this.options.darkLowpass !== null && Ambient.isDark();
            const now = this.context.currentTime;
            // The slider is linear to the ear, so the gain is its square.
            this.master.gain.setTargetAtTime(this.volume ** 2 * (dark ? this.options.darkGain : 1), now, 0.05);
            this.filter.frequency.setValueAtTime(dark ? this.options.darkLowpass : this.context.sampleRate / 2, now);
        }

        static isDark() {
            const scheme = getComputedStyle(document.documentElement).colorScheme.split(/\s+/);
            if (scheme.includes('dark') && !scheme.includes('light')) return true;
            if (scheme.includes('light') && !scheme.includes('dark')) return false;
            return matchMedia('(prefers-color-scheme: dark)').matches;
        }

        // Storage
        load(key) {
            if (!key) return null;
            try {
                return localStorage.getItem(key);
            } catch {
                return null;
            }
        }

        save(key, value) {
            if (!key) return;
            try {
                localStorage.setItem(key, value);
            } catch {}
        }

        // Rendering
        sync() {
            const { triggerAttribute, volumeAttribute } = this.options;
            for (const element of document.querySelectorAll(`[${triggerAttribute}]`)) {
                if (element instanceof HTMLInputElement && element.type === 'checkbox') element.checked = this.enabled;
                else if (element instanceof HTMLInputElement && element.type === 'radio') element.checked = element.getAttribute(triggerAttribute) === (this.enabled ? 'on' : 'off');
                else if (element.getAttribute(triggerAttribute) === 'toggle') element.setAttribute('aria-pressed', String(this.isAudible()));
            }
            for (const input of document.querySelectorAll(`input[type="range"][${volumeAttribute}]`)) {
                if (document.activeElement === input) continue;
                const min = window.nercone.Numbers.parse(input.getAttribute('min'), 0);
                const max = window.nercone.Numbers.parse(input.getAttribute('max'), 100);
                const value = String(min + (max - min) * this.volume);
                input.value = value;
                input.setAttribute('value', value);
            }
            // The color scheme may have changed with the page.
            this.connectOutput();
        }

        static ratioOf(input) {
            const min = window.nercone.Numbers.parse(input.getAttribute('min'), 0);
            const max = window.nercone.Numbers.parse(input.getAttribute('max'), 100);
            return window.nercone.Numbers.ratio(Number(input.value), min, max);
        }
    }

    window.nercone.AmbientMusic = AmbientMusic;
    window.nercone.Ambient = Ambient;
    window.nercone.register('ambient', new Ambient());
})();
