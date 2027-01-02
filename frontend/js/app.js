const $ = (id) => document.getElementById(id);
const get = (url) => fetch(url).then(r => {
  if (!r.ok) throw new Error(r.status);
  return r.json();
});
const make = (tag, className, text = "") =>
  Object.assign(document.createElement(tag), {className, textContent: text});

let product, issues;

function button(text, cluster, extra = "") {
  const b = make("button", "btn item " + extra, text);
  b.onclick = () => {
    document.querySelectorAll(".item.active").forEach(x => x.classList.remove("active"));
    b.classList.add("active");
    showReviews(cluster);
  };
  return b;
}

async function showReviews(cluster) {
  const rows = await get(`/api/products/${product}/issues/${cluster}`);
  $("reviews").replaceChildren(...(rows.length ? rows.map(r => {
    const card = make("article", "review");
    const s = make("select", "");
    s.setAttribute("aria-label", "Correct the issue");
    Object.entries(issues).forEach(([id, name]) => s.add(new Option(name, id)));
    s.value = cluster;
    s.onchange = async () => {
      const res = await fetch("/api/corrections", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({product_id: product, review: r.text,
                              old_cluster: cluster, new_cluster: Number(s.value)})
      });
      if (!res.ok) return alert("Could not save");
      await showProduct();
      showReviews(cluster);
    };
    card.append(
      make("div", "stars", "★".repeat(r.rating) + "☆".repeat(5 - r.rating)),
      make("strong", "", r.title), make("p", "", r.text), s);
    return card;
  }) : ["No reviews in this group."]));
}

async function showProduct() {
  try {
    const data = await get(`/api/products/${product}`);
    issues = data.issues;
    $("count").textContent = data.complaints;
    $("issueCount").textContent = Object.keys(issues).length;
    $("alertCount").textContent = data.alerts.length;
    const alerts = data.alerts.reverse().map(a =>
      button(`${a.quarter}: ${a.issue} (${a.count} complaints)`, a.cluster, "alert"));
    $("alerts").replaceChildren(...(alerts.length ? alerts : ["No spikes found."]));
    $("issues").replaceChildren(...Object.entries(issues).map(([id, name]) =>
      button(name, Number(id))));
  } catch (e) {
    $("alerts").textContent = "Could not load. Check that the server and MySQL are running.";
  }
}

async function start() {
  const list = await get("/api/products");
  if (!list.length) { $("alerts").textContent = "No products yet. Run the clustering script."; return; }
  list.forEach(id => $("product").add(new Option(id, id)));
  const wanted = new URLSearchParams(location.search).get("product");
  product = list.includes(wanted) ? wanted : list[0];
  $("product").value = product;
  $("product").onchange = () => {
    product = $("product").value;
    $("reviews").textContent = "Choose an alert or issue.";
    showProduct();
  };
  showProduct();
}

start();