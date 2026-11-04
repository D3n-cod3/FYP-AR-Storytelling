// Teacher dashboard charts (Chart.js) and click-to-sort tables.
(function () {
  // The numbers come from services/reports.py chart_data(), put in the page as JSON.
  const el = document.getElementById("chart-data");
  if (el && window.Chart) {
    const data = JSON.parse(el.textContent);
    // The same colours as the rest of the site (see static/css/app.css).
    const GREEN = "#4f8a3c", GOLD = "#d4a017", RED = "#b22222";
    Chart.defaults.font.family = '"Nunito", system-ui, sans-serif';

    // Draw a bar chart in the <canvas> with this id. `opts` can override the default settings.
    function bar(id, series, color, opts) {
      const canvas = document.getElementById(id);
      if (!canvas) return;
      new Chart(canvas, {
        type: "bar",
        data: { labels: series.labels, datasets: [{ data: series.values, backgroundColor: color, borderRadius: 6 }] },
        options: Object.assign({
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
        }, opts || {}),
      });
    }

    bar("chart-completion", data.story_completion, GREEN);
    // Quiz averages are percentages, so this chart's axis always goes up to 100.
    bar("chart-quizzes", data.quiz_averages, GOLD, {
      plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, max: 100 } },
    });
    bar("chart-terms", data.terms_per_pupil, RED);

    // Line chart of active pupils per day; labels are shortened from "2026-11-03" to "11-03".
    const activity = document.getElementById("chart-activity");
    if (activity) {
      new Chart(activity, {
        type: "line",
        data: {
          labels: data.activity.labels.map((d) => d.slice(5)),
          datasets: [{ data: data.activity.values, borderColor: GREEN, backgroundColor: "rgba(79,138,60,.15)", fill: true, tension: .3 }],
        },
        options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
      });
    }
  }

  // Click a column heading with data-sort to sort the table by it.
  document.querySelectorAll("table.sortable th[data-sort]").forEach((th, col) => {
    th.addEventListener("click", () => {
      const tbody = th.closest("table").querySelector("tbody");
      const numeric = th.dataset.sort === "num";
      // Each click flips between ascending and descending.
      const asc = th.dataset.dir !== "asc";
      th.dataset.dir = asc ? "asc" : "desc";
      const rows = Array.from(tbody.rows);
      rows.sort((a, b) => {
        const x = a.cells[col].textContent.trim(), y = b.cells[col].textContent.trim();
        const cmp = numeric ? (parseFloat(x) || 0) - (parseFloat(y) || 0) : x.localeCompare(y);
        return asc ? cmp : -cmp;
      });
      rows.forEach((r) => tbody.appendChild(r));  // appending an existing row moves it, so this reorders
    });
  });
})();
