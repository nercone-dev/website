(() => {
    class Sound {
        static DEFAULTS = {
            baseURL:           'https://assets.nercone.dev/sounds/ui/',
            // Each sound and its kind. A sound may cut short a sound of a lower kind that started just before it (see play()).
            sounds: {
                'tap':        'primary',
                'tick':       'primary',
                'toggle-on':  'primary',
                'toggle-off': 'primary',
                'open':       'secondary',
                'close':      'secondary',
                'navigate':   'secondary',
                'notify':     'notification',
                'success':    'notification',
                'warning':    'notification',
                'error':      'notification'
            },
            // The first format the browser can play is used. FLAC has no encoder delay, so it starts without a gap.
            formats:           [['audio/flac', '.flac'], ['audio/mpeg', '.mp3']],
            // On until the visitor turns it off. The choice is saved, and the sounds are not downloaded while it is off.
            enabled:           true,
            volume:            1,
            storageKey:        'nercone-sound',
            volumeStorageKey:  'nercone-sound-volume',
            triggerAttribute:  'data-sound-trigger',
            volumeAttribute:   'data-sound-volume',
            soundAttribute:    'data-sound',
            previewAttribute:  'data-sound-preview',
            toastSounds:       { information: 'notify', success: 'success', warning: 'warning', error: 'error' },
            toastSound:        'notify',
            // In milliseconds: ticks of a slider closer together than this are skipped.
            tickInterval:      80,
            // In milliseconds: a sound that is not loaded by then is dropped, because a late sound is worse than none.
            latency:           250,
            // Like Windows 11, a dark color scheme gets softer sounds: lowpassed at this frequency, and quieter by darkGain.
            // null turns it off.
            darkLowpass:       3500,
            darkGain:          0.85
        };
        static KINDS = ['primary', 'secondary', 'notification'];
        static BUTTON_TYPES = ['button', 'submit', 'reset', 'image'];
        // In milliseconds.
        static OVERLAP = 80;
        static NAVIGATION_COVER = 500;

        constructor(options = {}) {
            this.options = { ...Sound.DEFAULTS, ...options };
            this.baseURL = new URL(this.options.baseURL, document.baseURI).href;
            this.enabled = this.options.enabled;
            this.volume = this.options.volume;
            this.context = null;
            this.output = null;
            this.filter = null;
            this.files = new Map();
            this.buffers = new Map();
            this.voices = [];
            this.lastTick = -Infinity;
            // Until then (in performance.now() milliseconds), opening and closing make no sound: set during a page transition.
            this.quietUntil = -Infinity;
            this.abortController = null;
        }

        // Lifecycle
        init() {
            if (this.abortController) return;
            this.abortController = new AbortController();
            const signal = this.abortController.signal;
            const passive = { passive: true, signal };
            document.addEventListener('click',      this.onClick,     { signal });
            document.addEventListener('change',     this.onChange,    passive);
            document.addEventListener('input',      this.onInput,     passive);
            document.addEventListener('toggle',     this.onToggle,    { capture: true, passive: true, signal });
            document.addEventListener('toast-show', this.onToastShow, passive);
            window.addEventListener('popstate',     this.onPopState,  passive);

            const enabled = this.load(this.options.storageKey);
            if (enabled === 'on' || enabled === 'off') this.enabled = enabled === 'on';
            const volume = window.nercone.Numbers.parse(this.load(this.options.volumeStorageKey), null);
            if (volume !== null) this.volume = window.nercone.Numbers.clamp(volume, 0, 1);
            // Sounds are on (by default, or by the visitor's choice), so the files are downloaded now, and the first sound is not late.
            if (this.enabled) this.preload();
            this.sync();
        }

        // Called before a page transition swaps the page. The features that close their popups and menus for it come first,
        // and the toggle events of those fire later, so they are silenced from here until just after reinit().
        cleanup() {
            this.quietUntil = Infinity;
        }

        reinit() {
            this.init();
            this.sync();
            this.quietUntil = performance.now() + Sound.NAVIGATION_COVER;
        }

        destroy() {
            this.abortController?.abort();
            this.abortController = null;
            this.context?.close();
            this.context = null;
            this.output = null;
            this.filter = null;
            this.files.clear();
            this.buffers.clear();
            this.voices = [];
        }

        // Events
        onClick = (event) => {
            const target = event.target;
            if (!(target instanceof Element)) return;

            const preview = target.closest(`[${this.options.previewAttribute}]`);
            if (preview) {
                this.play(preview.getAttribute(this.options.previewAttribute), { force: true });
                return;
            }

            const trigger = target.closest(`[${this.options.triggerAttribute}]`);
            if (trigger) this.onTrigger(trigger);

            const input = target.closest('input');
            if (input) {
                // Other inputs, such as radio buttons, checkboxes and sliders, sound on change and input instead.
                if (Sound.BUTTON_TYPES.includes(input.type)) this.automatic(input, 'tap');
                return;
            }

            const link = target.closest('a[href], area[href]');
            if (link) {
                // Only a link to another page that a page transition has taken: a link that loads a new page would cut the sound off
                // at once, and a link within the page only scrolls.
                if (event.defaultPrevented && !Sound.isSameDocument(link.href)) this.automatic(link, 'navigate');
                return;
            }

            const control = target.closest('button, summary, [role="button"], [role="tab"], [role="menuitem"]');
            if (control) this.automatic(control, 'tap');
        };

        onChange = (event) => {
            const input = event.target;
            if (input instanceof HTMLSelectElement) {
                this.automatic(input, 'tap');
                return;
            }
            if (!(input instanceof HTMLInputElement)) return;
            if (input.type === 'checkbox') this.automatic(input, input.checked ? 'toggle-on' : 'toggle-off');
            else if (input.type === 'radio' && input.checked) this.automatic(input, 'toggle-on');
        };

        onInput = (event) => {
            const input = event.target;
            if (!(input instanceof HTMLInputElement) || input.type !== 'range') return;
            if (input.hasAttribute(this.options.volumeAttribute)) this.setVolume(Sound.ratioOf(input));
            const now = performance.now();
            if (now - this.lastTick < this.options.tickInterval) return;
            this.lastTick = now;
            this.automatic(input, 'tick');
        };

        onToggle = (event) => {
            const element = event.target;
            if (!(element instanceof HTMLElement)) return;
            // Manual popovers are kept in the top layer by scripts (such as the toast container), not opened by the visitor.
            const isSurface = element instanceof HTMLDialogElement || element instanceof HTMLDetailsElement || (element.popover && element.popover !== 'manual');
            if (!isSurface) return;
            // <details> fires toggle without newState in some browsers.
            const open = typeof event.newState === 'string' ? event.newState === 'open' : element.open;
            this.automatic(element, open ? 'open' : 'close');
        };

        onToastShow = (event) => {
            const variant = event.detail?.variant;
            this.automatic(event.target, this.options.toastSounds[variant] ?? this.options.toastSound);
        };

        onPopState = () => {
            this.play('navigate');
        };

        onTrigger(trigger) {
            const value = trigger.getAttribute(this.options.triggerAttribute);
            if (trigger instanceof HTMLInputElement && trigger.type === 'checkbox') this.set(trigger.checked);
            else if (value === 'on' || value === 'off') this.set(value === 'on');
            else if (value === 'toggle') this.set(!this.enabled);
        }

        // Plays SOUND for ELEMENT, unless the element or an ancestor names another sound with the sound attribute ("none" for silence).
        automatic(element, sound) {
            const named = element instanceof Element ? element.closest(`[${this.options.soundAttribute}]`) : null;
            this.play(named ? named.getAttribute(this.options.soundAttribute) : sound);
        }

        // Control
        isEnabled() {
            return this.enabled;
        }

        set(enabled, { save = true } = {}) {
            this.enabled = Boolean(enabled);
            if (save) this.save(this.options.storageKey, this.enabled ? 'on' : 'off');
            if (this.enabled) {
                this.ensureContext();
                this.preload();
            }
            this.sync();
        }

        setVolume(volume, { save = true } = {}) {
            if (!Number.isFinite(volume)) return;
            this.volume = window.nercone.Numbers.clamp(volume, 0, 1);
            if (save) this.save(this.options.volumeStorageKey, String(this.volume));
            this.sync();
        }

        isSound(name) {
            return typeof name === 'string' && Object.hasOwn(this.options.sounds, name);
        }

        // Plays the sound NAME when sounds are on, or always with force (for a sound the visitor asked to hear).
        // Resolves to true when it is played.
        async play(name, { force = false } = {}) {
            if (name === 'none' || (!this.enabled && !force)) return false;
            if (!this.isSound(name)) {
                console.error(`[nercone] sound.play(): unknown sound: ${name}`);
                return false;
            }
            const context = this.ensureContext();
            if (!context) return false;
            // Resuming is allowed only during a user gesture, such as the click that led here. Without one, the promise
            // stays pending until the next gesture, and the latency check below drops the sound then.
            const resuming = context.state === 'running' ? null : context.resume().catch(() => {});

            // Which sounds of one action are heard is decided here, in the order they were asked for, before any is loaded.
            const voice = this.admit(name);
            if (!voice) return false;
            const buffer = await this.bufferOf(name);
            if (resuming) await resuming;
            // A sound started on a suspended context would play whenever it resumes, long after its moment.
            if (voice.cancelled || !buffer || this.context !== context || context.state !== 'running') return false;
            if (!force && (!this.enabled || performance.now() - voice.time > this.options.latency)) return false;

            const source = context.createBufferSource();
            source.buffer = buffer;
            const gain = context.createGain();
            source.connect(gain).connect(this.connectOutput());
            source.start();
            voice.source = source;
            voice.gain = gain;
            voice.end = voice.time + buffer.duration * 1000;
            return true;
        }

        // Records a request for the sound NAME, and returns it, or null when it is not to be played.
        admit(name) {
            const now = performance.now();
            const kind = Sound.KINDS.indexOf(this.options.sounds[name]);
            this.voices = this.voices.filter(voice => !voice.cancelled && now < voice.end);
            const recent = this.voices.filter(voice => now - voice.time < Sound.OVERLAP);

            // The same sound twice at once (such as from two events of one action) is played once.
            if (recent.some(voice => voice.name === name)) return null;
            // A page transition closes the menu it was opened from, and the popups of the old page; the navigate sound stands for all.
            if ((name === 'open' || name === 'close') && (now < this.quietUntil || this.voices.some(voice => voice.name === 'navigate' && now - voice.time < Sound.NAVIGATION_COVER))) return null;
            // Of the sounds of one action, only the one of the highest kind is heard: a sound of a lower kind that comes just after
            // is skipped (such as the tap of the button that showed a toast, which shows it before the click reaches here),
            // and one that came just before is cut short (such as the tap of the button that opened a popup).
            if (recent.some(voice => voice.kind > kind)) return null;
            for (const voice of recent) {
                if (voice.kind < kind) Sound.cancel(voice);
            }

            // Until the sound is loaded, end is when it would be dropped as late.
            const voice = { name, kind, time: now, end: now + Math.max(this.options.latency, 1000), cancelled: false, source: null, gain: null };
            this.voices.push(voice);
            return voice;
        }

        static cancel(voice) {
            voice.cancelled = true;
            if (!voice.source) return;
            const now = voice.source.context.currentTime;
            voice.gain.gain.setTargetAtTime(0, now, 0.006);
            voice.source.stop(now + 0.05);
        }

        // Audio
        ensureContext() {
            if (this.context) return this.context;
            const AudioContext = window.AudioContext ?? window.webkitAudioContext;
            if (!AudioContext) return null;
            this.context = new AudioContext({ latencyHint: 'interactive' });
            this.output = this.context.createGain();
            this.filter = this.context.createBiquadFilter();
            this.filter.type = 'lowpass';
            // The Q of a lowpass BiquadFilterNode is in dB: -3.01 dB is a linear Q of 0.707, a Butterworth response without a peak.
            this.filter.Q.value = -3.01;
            this.output.connect(this.filter).connect(this.context.destination);
            return this.context;
        }

        // Sets the volume and the softening for the current color scheme, and returns the node the sounds are connected to.
        connectOutput() {
            const dark = this.options.darkLowpass !== null && Sound.isDark();
            const now = this.context.currentTime;
            // The slider is linear to the ear, so the gain is its square.
            this.output.gain.setValueAtTime(this.volume ** 2 * (dark ? this.options.darkGain : 1), now);
            this.filter.frequency.setValueAtTime(dark ? this.options.darkLowpass : this.context.sampleRate / 2, now);
            return this.output;
        }

        static isDark() {
            const scheme = getComputedStyle(document.documentElement).colorScheme.split(/\s+/);
            if (scheme.includes('dark') && !scheme.includes('light')) return true;
            if (scheme.includes('light') && !scheme.includes('dark')) return false;
            return matchMedia('(prefers-color-scheme: dark)').matches;
        }

        // Downloads every sound, without decoding: decoding needs an AudioContext, which is made only on a user gesture.
        preload() {
            for (const name of Object.keys(this.options.sounds)) this.fileOf(name);
        }

        // Resolves to the downloaded file of the sound NAME, or to null when it cannot be downloaded.
        // A failed download is tried again next time.
        fileOf(name) {
            if (!this.files.has(name)) {
                const promise = this.download(name).catch(error => {
                    console.error(`[nercone] sound: failed to download ${name}:`, error);
                    if (this.files.get(name) === promise) this.files.delete(name);
                    return null;
                });
                this.files.set(name, promise);
            }
            return this.files.get(name);
        }

        // Resolves to the decoded sound NAME, or to null when it cannot be loaded. A failed sound is tried again next time.
        bufferOf(name) {
            if (!this.buffers.has(name)) {
                const context = this.ensureContext();
                const promise = this.fileOf(name).then(data => {
                    if (!data || !context) return null;
                    // decodeAudioData() takes the data over, so a copy is decoded and the file stays for another context.
                    return context.decodeAudioData(data.slice(0));
                }).catch(error => {
                    console.error(`[nercone] sound: failed to decode ${name}:`, error);
                    return null;
                }).then(buffer => {
                    if (!buffer && this.buffers.get(name) === promise) this.buffers.delete(name);
                    return buffer;
                });
                this.buffers.set(name, promise);
            }
            return this.buffers.get(name);
        }

        async download(name) {
            const format = this.format();
            if (!format) throw new Error('no supported audio format');
            const response = await fetch(new URL(`${encodeURIComponent(name)}${format}`, this.baseURL), { credentials: 'omit' });
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.arrayBuffer();
        }

        format() {
            const audio = document.createElement('audio');
            return this.options.formats.find(([type]) => audio.canPlayType(type) !== '')?.[1] ?? null;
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
            for (const input of document.querySelectorAll(`input[${triggerAttribute}]`)) {
                if (input.type === 'checkbox') input.checked = this.enabled;
                else if (input.type === 'radio') input.checked = input.getAttribute(triggerAttribute) === (this.enabled ? 'on' : 'off');
            }
            for (const input of document.querySelectorAll(`input[type="range"][${volumeAttribute}]`)) {
                if (document.activeElement === input) continue;
                const min = window.nercone.Numbers.parse(input.getAttribute('min'), 0);
                const max = window.nercone.Numbers.parse(input.getAttribute('max'), 100);
                const value = String(min + (max - min) * this.volume);
                // The attribute too, so that observers of it (such as slider.js) see the change.
                input.value = value;
                input.setAttribute('value', value);
            }
        }

        static isSameDocument(href) {
            const url = new URL(href, document.baseURI);
            return url.origin === location.origin && url.pathname === location.pathname && url.search === location.search;
        }

        static ratioOf(input) {
            const min = window.nercone.Numbers.parse(input.getAttribute('min'), 0);
            const max = window.nercone.Numbers.parse(input.getAttribute('max'), 100);
            return window.nercone.Numbers.ratio(Number(input.value), min, max);
        }
    }

    window.nercone.Sound = Sound;
    window.nercone.register('sound', new Sound());
})();
