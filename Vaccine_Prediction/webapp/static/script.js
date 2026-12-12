// Update the <output> label next to each slider as it moves.
document.querySelectorAll('input[type="range"]').forEach((slider) => {
  const out = document.getElementById(`${slider.id}_out`);
  if (!out) return;

  const labels = slider.dataset.labels ? slider.dataset.labels.split(",") : null;

  const render = () => {
    out.textContent = labels ? labels[Number(slider.value)] : slider.value;
  };

  slider.addEventListener("input", render);
  render();
});

const form = document.getElementById("predict-form");
const submitBtn = form.querySelector(".submit-btn");
const placeholder = document.getElementById("result-placeholder");
const content = document.getElementById("result-content");
const heroFigure = document.getElementById("hero-figure");
const meterFill = document.getElementById("meter-fill");
const verdict = document.getElementById("verdict");

function collectPayload() {
  const payload = {};

  form.querySelectorAll('input[type="checkbox"]').forEach((el) => {
    payload[el.name] = el.checked ? 1 : 0;
  });

  form.querySelectorAll('input[type="range"]').forEach((el) => {
    payload[el.name] = Number(el.value);
  });

  form.querySelectorAll("select").forEach((el) => {
    payload[el.name] = el.value;
  });

  return payload;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submitBtn.disabled = true;
  submitBtn.textContent = "Predicting…";

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(collectPayload()),
    });

    if (!response.ok) {
      throw new Error(`Request failed (${response.status})`);
    }

    const data = await response.json();
    const pct = Math.round(data.probability * 100);

    placeholder.hidden = true;
    content.hidden = false;

    heroFigure.textContent = `${pct}%`;
    meterFill.style.width = `${pct}%`;
    const cutoff = Math.round(data.threshold * 100);
    verdict.textContent = data.prediction
      ? `Above the ${cutoff}% cut-off: flagged as possibly vaccinated`
      : `Below the ${cutoff}% cut-off: not flagged`;
    verdict.style.color = data.prediction ? "var(--series-blue)" : "var(--text-secondary)";
  } catch (err) {
    placeholder.hidden = false;
    content.hidden = true;
    placeholder.textContent = `Something went wrong: ${err.message}`;
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Predict";
  }
});
