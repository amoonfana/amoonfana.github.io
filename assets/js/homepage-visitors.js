(() => {
  const panel = document.querySelector("[data-visitor-stats]");
  if (!panel) return;

  const service = "https://www.stats4u.net";
  const counterId = panel.dataset.counterId;
  const onlineHosts = ["xygong.cn", "www.xygong.cn", "amoonfana.github.io"];
  const map = panel.querySelector("[data-visitor-map]");
  const placeholder = panel.querySelector("[data-map-placeholder]");
  const status = panel.querySelector("[data-map-status]");
  const number = new Intl.NumberFormat(document.documentElement.lang || "en");
  status.textContent = "Loading visitor map…";

  async function showStatistics() {
    try {
      const response = await fetch(
        service + "/live/" + counterId + "/stats.json",
        { credentials: "omit", referrerPolicy: "origin" }
      );
      if (!response.ok) throw new Error("Visitor statistics request failed");

      const stats = await response.json();
      if (
        !stats.totals ||
        !Number.isFinite(stats.totals.unique) ||
        !Number.isFinite(stats.totals.all) ||
        !Array.isArray(stats.countries)
      ) {
        throw new Error("Invalid visitor statistics");
      }

      panel.querySelector("[data-recent-visitors]").textContent = number.format(stats.totals.unique);
      panel.querySelector("[data-total-views]").textContent = number.format(stats.totals.all);

      if (stats.countries.length === 0) {
        status.textContent = "Visitor locations will appear as visits are recorded.";
        return;
      }

      const image = new Image();
      image.alt = "World map showing recent homepage visits by country or region";
      image.referrerPolicy = "origin";
      image.addEventListener("load", () => map.replaceChild(image, placeholder), { once: true });
      image.addEventListener("error", () => {
        status.textContent = "The visitor map is temporarily unavailable.";
      }, { once: true });
      image.src = service + "/c/" + counterId +
        "-map_w.svg?rl=1&tage=30&bg=none&kopf=0&zahlen=0&skala=1&dark=auto";
    } catch {
      status.textContent = "Visitor statistics are temporarily unavailable.";
    }
  }

  if (onlineHosts.includes(window.location.hostname)) {
    const tracker = new Image();
    tracker.referrerPolicy = "origin";
    tracker.addEventListener("load", showStatistics, { once: true });
    tracker.addEventListener("error", showStatistics, { once: true });
    tracker.src = service + "/c/" + counterId + "-981.svg";
  } else {
    showStatistics();
  }
})();
