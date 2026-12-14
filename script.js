const form = document.getElementById("calcForm");
const $ = (id) => document.getElementById(id);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = {
    fans: +$("fans").value, fanWatts: +$("fanWatts").value,
    lights: +$("lights").value, lightWatts: +$("lightWatts").value,
    acs: +$("acs").value, acWatts: +$("acWatts").value,
    tvs: +$("tvs").value, tvWatts: +$("tvWatts").value,
    hours: +$("hours").value, rate: +$("rate").value
  };
  if (Object.values(data).some(v => !Number.isFinite(v) || v < 0) || data.hours > 24) {
    $("status").textContent = "Please enter valid non-negative values. Hours must be 0–24.";
    return;
  }

  // The Java server calculates results when running. Browser calculation is the offline fallback.
  let result;
  try {
    const response = await fetch("/api/calculate", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify(data)
    });
    if (!response.ok) throw new Error("Server unavailable");
    result = await response.json();
  } catch {
    result = calculateInBrowser(data);
    $("status").textContent = "Calculated in browser mode. Start the Java server to enable server-side records.";
  }

  $("kwh").textContent = result.kwh.toFixed(1);
  $("bill").textContent = "₹" + result.bill.toFixed(2);
  $("co2").textContent = result.co2.toFixed(1) + " kg";
  $("level").textContent = result.level;
  $("meterFill").style.width = Math.min(100, result.kwh / 12) + "%";
  if (!$("status").textContent.startsWith("Calculated in browser")) {
    $("status").textContent = "Calculation complete. These are estimates for learning purposes.";
  }
});

function calculateInBrowser(d) {
  const watts = d.fans*d.fanWatts + d.lights*d.lightWatts +
                d.acs*d.acWatts + d.tvs*d.tvWatts;
  const kwh = watts * d.hours * 30 / 1000;
  return {
    kwh, bill: kwh*d.rate, co2: kwh*0.7,
    level: kwh < 100 ? "Green starter" : kwh < 250 ? "Eco explorer" :
           kwh < 450 ? "Energy mindful" : "Power saver challenge"
  };
}

const photoInput = $("photoInput"), preview = $("photoPreview");
let photoUrl = null;
photoInput.addEventListener("change", () => {
  if (photoUrl) URL.revokeObjectURL(photoUrl);
  const file = photoInput.files[0];
  if (!file) return;
  photoUrl = URL.createObjectURL(file);
  preview.src = photoUrl;
  preview.hidden = false;
});
$("clearPhoto").addEventListener("click", () => {
  photoInput.value = "";
  preview.removeAttribute("src");
  preview.hidden = true;
  if (photoUrl) URL.revokeObjectURL(photoUrl);
  photoUrl = null;
});

$("themeBtn").addEventListener("click", () => {
  document.body.classList.toggle("dark");
  $("themeBtn").textContent = document.body.classList.contains("dark") ? "☀" : "☾";
});


// Gentle reveal as visitors scroll down the page.
const revealTargets = document.querySelectorAll(
  ".stats, .section-heading, .workspace, .camera-panel, .tip-card"
);
revealTargets.forEach((element) => element.classList.add("reveal-on-scroll"));

if ("IntersectionObserver" in window) {
  const revealObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  revealTargets.forEach((element) => revealObserver.observe(element));
} else {
  revealTargets.forEach((element) => element.classList.add("is-visible"));
}
