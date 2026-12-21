// Entry for script.js. Files are bundled in this order.
// initializer.js defines window.nercone, which the other scripts use, so it comes first.
import "./initializer.js";
import "./theme.js";
import "./components/binding.js";
import "./components/chart.js";
import "./components/cursor.js";
import "./components/loading-overlay.js";
import "./components/popup.js";
import "./components/progress.js";
import "./components/heatmap.js";
import "./components/sidebar.js";
import "./components/slider.js";
import "./components/stack-bar.js";
import "./components/swatch.js";
import "./components/toast.js";
import "./components/view-transition.js";
// sound.js comes after view-transition.js: it tells a link taken by a page transition from one that loads a new page
// by whether the click was prevented, so its click listener must run after the one of view-transition.js.
import "./components/sound.js";
import "./components/ambient.js";
