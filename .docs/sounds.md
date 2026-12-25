# UI sounds and ambient music

The UI sounds and the ambient music of nercone.dev: what they are, why they sound the way they do, and why `sound.js` and `ambient.js` behave as they do. The user-facing description is the page `/design/sounds` (`public/templates/design/sounds.html`).

## Files

| Path | Contents |
| --- | --- |
| `tools/sounds/sources/ui.py` | The sounds, one `Earcon` (a `Song`) each, written as notes in seconds (tempo 60) |
| `tools/sounds/palette.py` | `wood()`, `glass()`, `bell()` (mallet voices) and `room()` (the reverb) |
| `tools/sounds/engine/instruments.py` | `Mallet`: modal synthesis of a struck bar |
| `tools/sounds/sources/millennium.py` | The song "Millennium", transcribed from a hummed recording (see [Millennium](#millennium)) |
| `public/static/assets/sounds/ui/` | The rendered `.flac`, `.mp3` and `.mid`. Generated: edit the sources and run `uv run build.py ui` in `tools/sounds` |
| `public/static/assets/scripts/components/sound.js` | The `sound` feature that plays them |
| `public/static/assets/scripts/components/ambient.js` | `AmbientMusic`, which makes the ambient music, and the `ambient` feature that plays it |
| `public/static/assets/styles/components/ambient.css` | The music button of the header (`base/default.html`) |

## Design

The direction comes from the recent system sound design of Windows 11 and Apple platforms and from the Material Design sound guidelines:

- Windows 11 rebuilt its sounds to be calm, saying Windows 10's sounds were sharp, and made the dark mode sounds softer than the light mode ones. Hence soft attacks, sine-based voices, and the dark-scheme lowpass.
- iOS 26 did not change its UI sounds with Liquid Glass, and iOS 27 only split the volume of system sounds from the ringtone. The lesson taken from it is that UI sounds are a separate, quieter layer, with their own volume.
- Material Design: sounds heard often must be short, quiet and without melody (primary UX sounds); state changes may be tonal (secondary); notifications are brighter. Upward motion means starting or opening, downward motion ending or closing, repetition waiting or attention. Silence is the default for frequent actions.

Decisions:

- **Three kinds**: primary (`tap`, `tick`, `toggle-on`, `toggle-off`), secondary (`open`, `close`, `navigate`), notification (`notify`, `success`, `warning`, `error`). Loudness grows with the kind: −34 to −28 LUFS, −27 to −26 LUFS, −22 to −21 LUFS. These are measured with the engine's BS.1770 meter, where a sound shorter than 400 ms counts as one block padded with silence; that is what makes a 40 ms click comparable with a 1 s chime.
- **Timbre**: every voice is a `Mallet`, a sum of decaying sine modes. `glass` uses the tuned-bar ratios 1 : 4 : 10 (two octaves and a little over three), which keep it consonant; inharmonic free-bar ratios (1 : 2.76 : 5.40) were considered and rejected as too clangy for a calm set. `wood` is a short marimba-like mode pair with a 2-semitone downward bend in 4 ms, which gives a click body without a pitch.
- **Key**: everything is in F major, the key of `zerc`, so overlapping sounds never clash and the set belongs with the startup chime.
- **Shapes**: on is higher than off; open rises a fourth and close falls the same fourth; success is a rising arpeggio resting on the keynote; warning repeats a note; error falls a minor third (B♭ to G) in a darker, lowpassed bell. `navigate` is a glass note gliding up 2 semitones into F5, distinct from all others.
- **Room**: a 0.45 s, low-cut room. Enough to round the strike off; any longer and frequent sounds smear into each other.
- **Lengths**: the files keep a short tail so the reverb is not cut, and end in exact silence (the master fade).

## Playback (`sound.js`)

- **On by default** (changed in December 2026 at the owner's request; until then sounds were off by default, because a website that makes sound unasked makes the visitor switch off what they did not ask for). What keeps that cost low: browsers allow sound only after a click or key press on the page, the choice is saved in `localStorage`, and the music, the part that plays without an action, can be turned off from the header of every page. While sounds are on, the files (about 0.5 MB of FLAC, cached for 7 days) are downloaded on each page load, but not decoded: decoding needs an `AudioContext`, and one created outside a user gesture starts suspended and makes Chrome warn. The context is made on the first gesture that plays a sound.
- **Web Audio, not `<audio>`.** `<audio>` has unpredictable start latency, and overlapping or cutting sounds is clumsy with it. A decoded `AudioBuffer` starts within one render quantum.
- **FLAC first.** MP3 starts with the encoder delay (about 1,100 samples plus the decoder delay), and not every browser removes it in `decodeAudioData()`. FLAC has no delay and every current browser decodes it. MP3 is only the fallback.
- **One action, one sound.** One click can cause several sounds (the button's `tap` and the popup's `open`, or a toast whose sound is asked for before the click reaches `sound.js`). Requests are recorded when they are made, before loading, so the outcome does not depend on which file finished decoding first. Within 80 ms, a request of a lower kind than a recent one is skipped, a recent one of a lower kind is cancelled (faded out in about 6 ms if already playing), and a repeat of the same sound is skipped. `open`/`close` are skipped within 500 ms of `navigate` and from `cleanup()` until 500 ms after `reinit()`, because a page transition closes the menu it was started from and the popups of the old page. A fixed timer from the click alone was not enough: the swap, and so the closing, comes only after the next page has been fetched.
- **Links**: `navigate` plays only for clicks that `view-transition.js` took (`event.defaultPrevented`), so `sound.js` must be registered after it (see `scripts/index.js`). A link that loads a new page plays nothing: the unload would cut the sound. A link within the page plays nothing either: `view-transition.js` takes it too, but it only scrolls.
- **Suspended context**: without a user gesture (such as a toast shown on load) the `AudioContext` stays suspended, and a source started on it would play at the next gesture, long after its moment. `play()` waits for `resume()` and drops the sound if the context is still not running or the wait was longer than `latency`.
- **`<dialog>` toggle**: `open`/`close` of popups rely on the `toggle` event of `<dialog>` (Chrome 132, Firefox 133, Safari 26). Older browsers play nothing for them. `popup.js` was not made to fire its own event, because native invoker commands open dialogs without it.
- **Manual popovers** are ignored: `TopLayer` hides and shows them to reorder the top layer, which fires `toggle` with no action from the visitor.
- **Late sounds are dropped** after 250 ms (`latency`), except previews, which the visitor asked for.
- **Volume** is squared into the gain, so the slider feels even. The dark-scheme filter (3.5 kHz Butterworth lowpass, ×0.85; the `Q` of a lowpass `BiquadFilterNode` is in dB, so it is −3.01) is chosen from the computed `color-scheme` of the root, falling back to `prefers-color-scheme` for themes that allow both.
- **CSP and CORS**: `fetch()` falls under `connect-src`, so `assets.nercone.dev` is in it. Responses with `audio/*` get `Access-Control-Allow-Origin: *`, like fonts and images, because the pages fetch them from another origin, and are cached for 7 days like fonts, because they are downloaded on every page load while sounds are on.

## Ambient music (`ambient.js`)

Calm music under every page, after the menu music of game consoles (PlayStation) and the background music of Opera GX, whose music changes with clicking, typing and scrolling.

### Music

- **Made while it plays.** `AmbientMusic` schedules oscillators on an `AudioContext` a second ahead. Rejected: a loop rendered with `tools/sounds`. Because the music is on by default, every visitor would download it (about 1–5 MB for 1–2 minutes, depending on the format), its decoded `AudioBuffer` would take 20–35 MB of memory, and a loop that is heard for long becomes noticeable. A generated one downloads nothing, takes little memory, and never repeats. Its cost is CPU: about 10–20 oscillators at once and a 3 s stereo `ConvolverNode`, which is suspended whenever the music is silent.
- **Harmony.** F major, the key of the UI sounds and `zerc`, so that the UI sounds always fit over it. Six chords (F, Dm, B♭, Gm, C, Am), each a seventh or ninth chord whose pad voicing leaves out the root (the bass has it), so consecutive chords share notes and glide into each other. The next chord is chosen at random from a short list per chord (`CHORDS[...].next`), which keeps common progressions (B♭→C→F, Gm→C) without a fixed order. A chord lasts 10, 12 or 14 s, with a 4 s attack and a 6 s release, so the pads crossfade.
- **Timbre.** Pads: two triangle oscillators per note, detuned by ±5 cents, through a shared Butterworth lowpass. Bass: a sine pair. Melody: the `glass` mallet of the UI sounds (modes 1 : 4 : 10), with a 3 s decay, a 0.75 s echo that darkens with each repeat, and a large synthetic room (decaying noise whose lowpass closes over 3 s).
- **Melody.** A note every 3–7 s, from the notes of the chord (three times as likely) or the F major pentatonic scale, between C5 and A6, preferring notes near the last one. Never the same note twice in a row.
- **Activity.** Clicks (+0.12), key presses (+0.03) and scrolling (+0.015 at most every 100 ms) add to an activity value from 0 to 1 that falls back with a 15 s time constant. It opens the pad lowpass from 900 Hz to 2.4 kHz (exponentially) and shortens the time between notes to 0.7–2 s. Each click already plays a UI sound, so the music reacts with brightness and density, not with a note of its own.
- **Navigation.** A page transition moves to the next chord within 0.5 s, unless the current chord began less than 4 s (its attack) ago, so that quick clicks through pages do not churn the chords.
- **Level.** At volume 1, about −22 dBFS RMS with peaks at about −9 dBFS (measured with an `OfflineAudioContext`). The default volume is 0.5, a gain of 0.25 (−12 dB), so about −34 dBFS: below the UI sounds.

### Playback

- **On by default, but only after a gesture.** The `AudioContext` is made on the first event that grants user activation (`pointerdown`, `pointerup`, `keydown`, `touchend`, `click`), so Chrome does not warn about a context made without one. The music fades in over about 4 s.
- **Silent when it should be.** It fades out in 0.6 s and the context is suspended while the music is off, while the tab is hidden (`visibilitychange`), and while an `<audio>` or `<video>` of the page plays (`play`/`pause`/`ended`/`emptied`, caught on `document` in the capture phase because they do not bubble), like the option of Opera GX to mute its music for other audio. Media in iframes (such as embedded players) cannot be seen this way.
- **Across pages.** The feature keeps its context through page transitions; a full page load starts again from the first gesture.
- **The header button shows what is heard.** Until the music has started on a page, it is on but silent, so the button shows it as off (`aria-pressed="false"`), and pressing it starts it; once started, pressing it turns it off. A gesture on the button itself does not start the music, or its own click would then turn it off again. (First version: the button showed the saved choice, so the first press on a fresh page, meant to start the music, saved "off".)
- **Robustness.** A choice made in another tab follows through the `storage` event. The suspend after a fade-out is a single cancellable timer, so a quick hide, show and hide does not cut the second fade. After a stall of the main thread longer than the lookahead, overdue notes start once, now, not all at once. `statechange` calls `update()`, so the music comes back after an interruption (such as a call on iOS). A volume of 0 suspends the context like turning it off. Removed media elements are pruned on every update, because their `pause` event fires while detached and is not seen on `document`.
- **Separate from the UI sounds.** Its own switch, volume and `localStorage` keys (`nercone-ambient`, `nercone-ambient-volume`), because a visitor may want one without the other. The header button switches only the music: the music is the sound that plays without an action, so that is the one that must be easy to stop from every page.
- **Dark scheme.** The same 3.5 kHz lowpass and ×0.85 gain as the UI sounds, checked at each chord change and page.

## Millennium

`tools/sounds/sources/millennium.py` is a 7-minute song made from a recording of the owner humming while tapping a foot. The recording is not in the repository. `MELODY` is the transcription; everything else is arrangement.

### How the recording was read

- **Taps and voice were separated by frequency.** The taps lie below about 85 Hz, the voice above about 90 Hz. In a breath the pitch tracker sometimes follows a tap, near 39 (MIDI). Dropping everything that low also dropped the lowest sung note, F2 (41); it was found again in the harmonics above 150 Hz, where the taps do not reach.
- **A tap is an eighth.** The melody moves in steps of one or two taps, and its long notes fall every 8 taps, so 8 taps are a 4/4 bar. The recording speeds up from about 88 to 103 BPM; the song keeps its average, 96 BPM.
- **Scale: D♭ major pentatonic, ending on B♭** (written as B♭ minor). The one unclear note lies at 48.6 on average, between C (48) and D♭ (49). It was read as D♭: the other notes are about 0.07 flat, and it lies 2.9 above the B♭ and 2.2 below the E♭ around it. Read as C, the scale would be A♭ major pentatonic, which fits the whole recording worse.
- **Breaths.** A gap of up to two taps after a note is a breath, and the note is held through it. Longer gaps are rests. In a few places a breath made the bar longer or shorter; the bar is restored to 8 taps. The largest change is at bars 117–118: the recording has about 18 taps from bar 116 to bar 119 and the song has 24, so that the sections after it stay on the 8-bar grid. The accompaniment fills the rest of bar 118.
- **Uncertain notes.** The A♭2 on the first beat of bars 155 and 163 and in bar 167 is sung between F2 and A♭2; the first two follow the same figure in bars 149, 154, 157 and 162.
- **Not written as notes**: the scoops into and overshoots around a new note, slides between notes, and a wobble of about a semitone once per tap on held notes. The wobble is weak wherever the taps are weak, so it comes from the body shaking, not from the melody.
- **Form.** The same figure returns in bars 11, 27, 43 and 59, exactly 16 bars apart, which gives two bars of introduction and 21 sections of 8 bars. The loudness of the taps changes at the same borders (it enters at bar 11, drops at bar 75, and is loudest from bar 139), so the arrangement follows it.

### Arrangement

- **Chords** are not in the recording. For each section, the progression was chosen among common four-chord ones by how much of the melody falls on chord tones. The fourth of the A♭ chord replaces its third in bars where the melody sings D♭, because C and D♭ would clash.
- **`Taps`** keeps the foot taps as a soft thud on every eighth in the introduction and in the sections without drums, and swells into the climax.
- The melody sounds an octave above the hum (`Lead`, `Keys`), with `Hum` at the original pitch.
