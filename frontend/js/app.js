const get = (url) => fetch(url).then(r => {
  if (!r.ok) throw new Error(r.status);
  return r.json();
});

async function showReviews(cluster) {
  const rows = await get(`/api/issues/${cluster}/reviews`);
  document.getElementById("reviews").replaceChildren(...rows.map(r => {
    const p = document.createElement("p");
    p.textContent = `${r.rating}★ ${r.title}: ${r.text}`;

    const s = document.createElement("select");
    ["Packaging", "Size and fit", "Quality", "Rust", "Not working", "Taste"]
      .forEach((name, i) => s.add(new Option(name, i)));
    s.value = cluster;
    s.onchange = async () => {
      const res = await fetch("/api/corrections", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({review: r.text, old_cluster: cluster, new_cluster: Number(s.value)})
      });
      alert(res.ok ? "Saved" : "Failed");
    };
    p.append(" ", s);
    return p;
  }));
}

async function showAlerts() {
  const box = document.getElementById("alerts");
  try {
    const alerts = await get("/api/alerts");
    box.replaceChildren(...alerts.reverse().map(a => {
      const b = document.createElement("button");
      b.textContent = `${a.quarter} · ${a.issue} · ${a.count} complaints`;
      b.onclick = () => showReviews(a.cluster);
      return b;
    }));
  } catch (e) {
    box.textContent = "Could not load alerts.";
  }
}

showAlerts();