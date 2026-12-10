const form = document.getElementById("churnForm");
const result = document.getElementById("result");
const submitBtn = form.querySelector("button[type=submit]");
const field = (id) => document.getElementById(id);

const NUMBERS = ["SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"];
const ADD_ONS = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"];

// A missing phone or internet service decides the fields that depend on it.
function syncDependent(parent, children, noValue) {
  const without = field(parent).value === "No";
  children.forEach((id) => {
    const child = field(id);
    if (without) child.value = noValue;
    else if (child.value === noValue) child.value = "";
    child.disabled = without;
  });
}
const syncPhone = () => syncDependent("PhoneService", ["MultipleLines"], "No phone service");
const syncInternet = () => syncDependent("InternetService", ADD_ONS, "No internet service");
field("PhoneService").addEventListener("change", syncPhone);
field("InternetService").addEventListener("change", syncInternet);

field("exampleBtn").addEventListener("click", () => {
  const example = {
    gender: "Female", SeniorCitizen: 0, Partner: "No", Dependents: "No",
    PhoneService: "Yes", MultipleLines: "No", InternetService: "Fiber optic",
    OnlineSecurity: "No", OnlineBackup: "No", DeviceProtection: "No", TechSupport: "No",
    StreamingTV: "Yes", StreamingMovies: "Yes", tenure: 2, Contract: "Month-to-month",
    PaperlessBilling: "Yes", PaymentMethod: "Electronic check", MonthlyCharges: 95, TotalCharges: 190,
  };
  field("PhoneService").value = example.PhoneService;
  field("InternetService").value = example.InternetService;
  syncPhone();
  syncInternet();
  Object.entries(example).forEach(([id, value]) => (field(id).value = value));
});

function showError(message) {
  result.dataset.risk = "error";
  result.innerHTML = "<h2>Could not predict</h2><p></p>";
  result.querySelector("p").textContent = message;
}

function showPrediction({ churn_probability: percent, risk_level: risk, prediction }) {
  const threshold = Number(result.dataset.threshold);
  const advice = prediction === "Churn" ? "Worth a retention offer." : "No action needed.";
  result.dataset.risk = risk.toLowerCase();
  result.innerHTML = `
    <h2>Result</h2>
    <p class="percent">${Number(percent)}%</p>
    <p class="muted">chance of churning</p>
    <div class="meter"><span style="width:${Number(percent)}%"></span><i style="left:${threshold}%"></i></div>
    <p><span class="badge badge-${risk.toLowerCase()}">${risk} risk</span></p>
    <p><strong>${prediction === "Churn" ? "Likely to churn" : "Likely to stay"}.</strong> ${advice}</p>
    <p class="muted small">The line on the bar marks ${threshold}%, where a customer is predicted to churn.</p>`;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  // Read every field by id, including the disabled ones.
  const data = {};
  form.querySelectorAll("select, input").forEach((el) => {
    data[el.id] = NUMBERS.includes(el.id) ? Number(el.value) : el.value;
  });

  submitBtn.disabled = true;
  submitBtn.textContent = "Predicting...";
  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const body = await response.json();
    if (!response.ok) throw new Error(body.error || "The prediction failed.");
    showPrediction(body);
  } catch (error) {
    showError(error.message);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Predict churn";
    if (window.innerWidth < 900) result.scrollIntoView({ behavior: "smooth" });
  }
});
