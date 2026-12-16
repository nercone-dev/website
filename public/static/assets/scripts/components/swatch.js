(() => {
    class Swatch {
        static DEFAULTS = {
            attribute:       'data-swatch',
            formatAttribute: 'data-swatch-format',
            format:          'variable',
            toast:           true,
            copiedMessage:   value => `Copied ${value}`,
            failedMessage:   value => `Could not copy ${value}`
        };
        static FORMATS = ['variable', 'rgb', 'hex'];

        constructor(options = {}) {
            this.options = { ...Swatch.DEFAULTS, ...options };
            this.abortController = null;
        }

        // Lifecycle
        init() {
            if (this.abortController) return;
            this.abortController = new AbortController();
            document.addEventListener('click', this.onClick, { signal: this.abortController.signal });
        }

        reinit() {
            this.init();
        }

        destroy() {
            this.abortController?.abort();
            this.abortController = null;
        }

        // Events
        onClick = (event) => {
            if (event.defaultPrevented) return;
            const swatch = event.target.closest?.(`[${this.options.attribute}]`);
            if (!swatch) return;
            this.copy(swatch);
        };

        // Control
        async copy(swatch, format = this.formatOf(swatch)) {
            const toast = this.options.toast ? window.nercone.get('toast') : null;
            let value = null;
            try {
                value = this.valueOf(swatch, format);
                await navigator.clipboard.writeText(value);
            } catch (error) {
                console.error('[nercone] swatch.copy() failed:', error);
                toast?.show(this.options.failedMessage(value ?? this.propertyOf(swatch)), { variant: 'error' });
                return false;
            }
            toast?.show(this.options.copiedMessage(value), { variant: 'success' });
            return true;
        }

        formatOf(swatch) {
            const { formatAttribute, format } = this.options;
            return swatch.closest(`[${formatAttribute}]`)?.getAttribute(formatAttribute) ?? format;
        }

        propertyOf(swatch) {
            return swatch.getAttribute(this.options.attribute);
        }

        valueOf(swatch, format) {
            const property = this.propertyOf(swatch);
            if (!Swatch.isCustomProperty(property)) throw new Error(`not a custom property: ${property}`);
            switch (format) {
                case 'variable': return `var(${property})`;
                case 'rgb':      return Swatch.toRGB(Swatch.colorOf(swatch, property));
                case 'hex':      return Swatch.toHex(Swatch.colorOf(swatch, property));
                default:         throw new Error(`unknown format: ${format}`);
            }
        }

        // Colors
        static isCustomProperty(property) {
            return typeof property === 'string' && property.startsWith('--') && property.length > 2;
        }

        // Returns { red, green, blue, alpha } in sRGB of the custom property as seen from element:
        // red, green and blue from 0 to 255, alpha from 0 to 1.
        static colorOf(element, property) {
            if (getComputedStyle(element).getPropertyValue(property).trim() === '') throw new Error(`${property} is not defined`);
            // A custom property holds tokens, not a color, so it is resolved through a real color property.
            const probe = document.createElement('span');
            probe.hidden = true;
            probe.style.color = `var(${property})`;
            element.append(probe);
            const computed = getComputedStyle(probe).color;
            probe.remove();
            const color = Swatch.parse(computed);
            if (!color) throw new Error(`${property} is not an sRGB color: ${computed}`);
            return color;
        }

        // Parses the computed value of a color and converts it to sRGB, clipping
        // channels outside the sRGB gamut as the screen does. Accepts rgb(), rgba(),
        // color(srgb ...), oklab(), and oklch(); anything else (such as
        // color(display-p3 ...) or hsl()) returns null instead of a guess.
        static parse(value) {
            const match = /^(rgba?|color|oklab|oklch)\(([^()]*)\)$/i.exec(value.trim());
            if (!match) return null;
            const name = match[1].toLowerCase();
            let tokens = match[2].trim().split(/[\s,/]+/).filter(Boolean);
            let scale = 255;
            if (name === 'color') {
                if (tokens.shift()?.toLowerCase() !== 'srgb') return null;
                scale = 1;
            }
            if (tokens.length !== 3 && tokens.length !== 4) return null;

            const alpha = tokens.length === 4 ? Swatch.parseComponent(tokens[3], 1) : 1;
            const channels = name === 'oklab' || name === 'oklch'
                ? Swatch.parseOklab(tokens, name === 'oklch')
                : tokens.slice(0, 3).map(token => Swatch.parseComponent(token, scale) / scale * 255);
            if (![...channels, alpha].every(Number.isFinite)) return null;
            const { clamp } = window.nercone.Numbers;
            return {
                red:   clamp(channels[0], 0, 255),
                green: clamp(channels[1], 0, 255),
                blue:  clamp(channels[2], 0, 255),
                alpha: clamp(alpha, 0, 1)
            };
        }

        // Converts the first three tokens of oklab() or oklch() to sRGB channels
        // from 0 to 255. Percentages follow the spec reference ranges: 100% is 1
        // for the lightness and 0.4 for a, b, and C. Linear values outside the
        // gamut are clipped before the transfer function, which is the clipping
        // the screen applies. A fourth token, the alpha, is ignored here.
        static parseOklab(tokens, isLch) {
            const lightness = Swatch.parseComponent(tokens[0], 1);
            const aOrC = Swatch.parseComponent(tokens[1], 0.4); // a in oklab(), C in oklch()
            let a = aOrC;
            let b = aOrC;
            if (isLch) {
                const hue = Swatch.parseAngle(tokens[2]) * Math.PI / 180;
                a = aOrC * Math.cos(hue);
                b = aOrC * Math.sin(hue);
            } else {
                b = Swatch.parseComponent(tokens[2], 0.4);
            }
            const l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3;
            const m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3;
            const s = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3;
            return [
                 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
            ].map(value => {
                const clipped = Math.min(1, Math.max(0, value));
                return (clipped <= 0.0031308 ? 12.92 * clipped : 1.055 * clipped ** (1 / 2.4) - 0.055) * 255;
            });
        }

        // Parses an angle token to degrees: none, a number, or deg, grad, rad, turn.
        static parseAngle(token) {
            if (token.toLowerCase() === 'none') return 0;
            const match = /^([-+]?[\d.]+(?:e[-+]?\d+)?)(deg|grad|rad|turn)?$/i.exec(token);
            if (!match) return NaN;
            const value = Number(match[1]);
            switch (match[2]?.toLowerCase()) {
                case 'grad': return value * 0.9;
                case 'rad':  return value * 180 / Math.PI;
                case 'turn': return value * 360;
                default:     return value;
            }
        }

        static parseComponent(token, scale) {
            if (token.toLowerCase() === 'none') return 0;
            if (token.endsWith('%')) return Number(token.slice(0, -1)) / 100 * scale;
            return Number(token);
        }

        static toRGB({ red, green, blue, alpha }) {
            const channels = [red, green, blue].map(Math.round).join(' ');
            const opacity = Number(alpha.toFixed(3));
            return opacity === 1 ? `rgb(${channels})` : `rgb(${channels} / ${opacity})`;
        }

        static toHex({ red, green, blue, alpha }) {
            const hex = channel => Math.round(channel).toString(16).padStart(2, '0');
            const opacity = Math.round(alpha * 255);
            return `#${hex(red)}${hex(green)}${hex(blue)}${opacity === 255 ? '' : hex(opacity)}`;
        }
    }

    window.nercone.Swatch = Swatch;
    window.nercone.register('swatch', new Swatch());
})();
