// Anti-FOUC theme initializer loaded as an external same-origin script (zero unsafe-inline CSP).
(function initQuantFlowTheme() {
  try {
    var theme = localStorage.getItem("quantflow-theme");
    if (theme !== "light") {
      document.documentElement.classList.add("dark");
    }
  } catch {
    document.documentElement.classList.add("dark");
  }
})();
