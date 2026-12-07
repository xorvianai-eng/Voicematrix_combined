(() => {
  "use strict";

  const { categories, products } = window.VM_DATA;
  const categoryById = Object.fromEntries(categories.map(category => [category.id, category]));
  const productById = Object.fromEntries(products.map(product => [product.id, product]));
  const STORAGE_KEY = "voicematrix-product-shortlist";

  const elements = {
    header: document.getElementById("site-header"),
    heroMap: document.getElementById("hero-family-map"),
    mosaic: document.getElementById("product-mosaic"),
    filters: document.getElementById("family-filters"),
    statusFilters: document.getElementById("status-filters"),
    familyGrid: document.getElementById("family-grid"),
    search: document.getElementById("product-search"),
    sort: document.getElementById("product-sort"),
    list: document.getElementById("product-list"),
    count: document.getElementById("results-count"),
    reset: document.getElementById("reset-filters"),
    empty: document.getElementById("empty-state"),
    emptyReset: document.getElementById("empty-reset"),
    productDialog: document.getElementById("product-dialog"),
    dialogFamily: document.getElementById("dialog-family"),
    dialogImage: document.getElementById("dialog-product-image"),
    dialogName: document.getElementById("dialog-product-name"),
    dialogAlias: document.getElementById("dialog-alias"),
    dialogDescription: document.getElementById("dialog-description"),
    dialogStatus: document.getElementById("dialog-status"),
    dialogShortlist: document.getElementById("dialog-shortlist"),
    related: document.getElementById("related-products"),
    shortlistDialog: document.getElementById("shortlist-dialog"),
    shortlistContent: document.getElementById("shortlist-content"),
    copyShortlist: document.getElementById("copy-shortlist"),
    downloadShortlist: document.getElementById("download-shortlist"),
    clearShortlist: document.getElementById("clear-shortlist"),
    toast: document.getElementById("toast")
  };

  function loadShortlist() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
      return new Set(Array.isArray(saved) ? saved.filter(id => productById[id]) : []);
    } catch {
      return new Set();
    }
  }

  const state = {
    query: "",
    category: "all",
    sort: "portfolio",
    status: "all",
    shortlist: loadShortlist()
  };

  let toastTimer;

  function saveShortlist() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...state.shortlist]));
    } catch {
      showToast("Shortlist updated for this visit; browser storage is unavailable.");
    }
  }

  function showToast(message) {
    elements.toast.textContent = message;
    elements.toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => elements.toast.classList.remove("show"), 2800);
  }

  function bookmarkIcon() {
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 4.5h11v16L12 17l-5.5 3.5z"></path></svg>';
  }

  function productSearchText(product) {
    const category = categoryById[product.category];
    return [product.name, product.alias, product.description, category.brand, category.title]
      .filter(Boolean).join(" ").toLowerCase();
  }

  function getVisibleProducts() {
    const query = state.query.trim().toLowerCase();
    const visible = products.filter(product => {
      const inCategory = state.category === "all" || product.category === state.category;
      const inStatus = state.status === "all" || product.status === state.status;
      const matchesQuery = !query || productSearchText(product).includes(query);
      return inCategory && inStatus && matchesQuery;
    });

    if (state.sort === "az") {
      return [...visible].sort((a, b) => a.name.localeCompare(b.name));
    }
    if (state.sort === "family") {
      return [...visible].sort((a, b) => {
        const familyOrder = a.category.localeCompare(b.category);
        return familyOrder || products.indexOf(a) - products.indexOf(b);
      });
    }
    return visible;
  }


  function renderStatusFilters() {
    if (!elements.statusFilters) return;
    const statuses = [
      { id: "all", label: "All products" },
      { id: "launch", label: "First launch" },
      { id: "soon", label: "Coming soon" }
    ];
    elements.statusFilters.innerHTML = "";
    statuses.forEach((s) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "filter-button";
      chip.dataset.statusFilter = s.id;
      chip.textContent = s.label;
      chip.setAttribute("aria-pressed", String(state.status === s.id));
      if (state.status === s.id) chip.classList.add("active");
      chip.addEventListener("click", () => {
        state.status = s.id;
        renderStatusFilters();
        renderProducts();
      });
      elements.statusFilters.append(chip);
    });
  }

  function productCard(product) {
    const family = window.VM_DATA.categories.find((c) => c.id === product.category);
    const article = document.createElement("article");
    article.className = "product-card";
    article.innerHTML = `
      <div class="product-card-media"><img src="./assets/${product.id}.webp" alt="${product.name} interface concept" loading="lazy" onerror="this.parentElement.classList.add('media-missing')"></div>
      <div class="product-card-body">
        <div class="product-card-top">
          <span class="product-card-name">${product.name}</span>
          <i class="badge ${product.status === "launch" ? "badge-launch" : "badge-soon"}">${product.status === "launch" ? "First launch" : "Coming soon"}</i>
        </div>
        <p class="product-card-desc">${product.description}</p>
        <div class="product-card-meta">
          <span class="mono">${family ? family.brand : product.category}</span>
          <button class="text-link" type="button" data-card-view="${product.id}">View <span aria-hidden="true">→</span></button>
        </div>
      </div>`;
    return article;
  }

  function renderLaunchGrid() {
    const grid = document.getElementById("launch-grid");
    if (!grid) return;
    grid.innerHTML = "";
    window.VM_DATA.firstLaunch.forEach((id) => {
      const product = window.VM_DATA.products.find((p) => p.id === id);
      if (product) grid.append(productCard(product));
    });
  }

  function renderSoonGrid() {
    const grid = document.getElementById("soon-grid");
    if (!grid) return;
    grid.innerHTML = "";
    window.VM_DATA.products
      .filter((p) => p.status === "soon")
      .forEach((product) => grid.append(productCard(product)));
  }

  function renderEcosystem() {
    const grid = document.getElementById("eco-grid");
    if (!grid) return;
    const engines = [
      { id: "adcraft", role: "Acquisition engine", line: "Supports marketing campaigns, advertising workflows and customer acquisition across the ecosystem." },
      { id: "omnireachai", role: "Engagement engine", line: "Omnichannel messaging and customer communication workflows that keep audiences connected." },
      { id: "merchion", role: "Content production engine", line: "AI-powered marketing content production — the creation core of the commercial engine." }
    ];
    grid.innerHTML = "";
    engines.forEach((engine) => {
      const product = window.VM_DATA.products.find((p) => p.id === engine.id);
      if (!product) return;
      const card = document.createElement("article");
      card.className = "eco-card";
      card.innerHTML = `
        <div class="eco-media"><img src="./assets/${product.id}.webp" alt="${product.name} interface concept" loading="lazy" onerror="this.parentElement.classList.add('media-missing')"></div>
        <p class="micro-label">${engine.role}</p>
        <h3>${product.name}</h3>
        <p>${engine.line}</p>
        <button class="text-link" type="button" data-card-view="${product.id}">View ${product.name} <span aria-hidden="true">→</span></button>`;
      grid.append(card);
    });
  }

  function renderStats() {
    const total = window.VM_DATA.products.length;
    const launch = window.VM_DATA.products.filter((p) => p.status === "launch").length;
    const soon = total - launch;
    const fams = window.VM_DATA.categories.length;
    const set = (key, value) => {
      const el = document.querySelector(`[data-stat="${key}"]`);
      if (el) el.textContent = value;
    };
    set("total", String(total).padStart(2, "0"));
    set("families", String(fams).padStart(2, "0"));
    set("launch", String(launch).padStart(2, "0"));
    set("soon", String(soon).padStart(2, "0"));
  }

  function setHeroCopy() {
    const meta = window.VM_DATA.meta || {};
    const eyebrow = document.getElementById("hero-eyebrow");
    const kicker = document.getElementById("hero-kicker");
    const intro = document.getElementById("hero-description");
    if (eyebrow && meta.heroEyebrow) eyebrow.textContent = meta.heroEyebrow;
    if (kicker && meta.heroKicker) kicker.textContent = meta.heroKicker;
    if (intro && meta.heroDescription) intro.textContent = meta.heroDescription;
  }

  function renderHeroMap() {
    elements.heroMap.innerHTML = categories.map((category, index) => {
      const count = products.filter(product => product.category === category.id).length;
      return `<button class="map-row" type="button" data-family-jump="${category.id}" aria-label="View ${category.brand}, ${count} products">
        <span class="map-number">0${index + 1}</span>
        <span class="map-name">${category.brand.replace("VoiceMatrix ", "")}</span>
        <span class="map-count">${String(count).padStart(2, "0")} →</span>
      </button>`;
    }).join("");
  }

  function renderMosaic() {
    const featured = ["biblion", "adcraft", "matrixlive", "retinaiq", "xorcanva", "omnireachai"];
    elements.mosaic.innerHTML = featured.map((id, index) => {
      const product = productById[id];
      return `<button class="float-card fc${index + 1}" type="button" data-details="${id}" aria-label="View details for ${product.name}">
        <img src="./assets/${id}.webp" alt="" width="1200" height="800" decoding="async">
        <span class="float-caption"><span>${product.name}</span><span>View →</span></span>
      </button>`;
    }).join("");
  }

  function renderFilters() {
    const filterData = [{ id: "all", brand: "All products" }, ...categories];
    elements.filters.innerHTML = filterData.map(category => {
      const count = category.id === "all" ? products.length : products.filter(product => product.category === category.id).length;
      const label = category.id === "all" ? category.brand : category.brand.replace("VoiceMatrix ", "");
      return `<button class="filter-button" type="button" data-filter="${category.id}" aria-pressed="${state.category === category.id}">${label}<span>${count}</span></button>`;
    }).join("");
  }

  function renderFamilyGrid() {
    elements.familyGrid.innerHTML = categories.map((category, index) => {
      const count = products.filter(product => product.category === category.id).length;
      return `<button class="family-card" type="button" data-family-jump="${category.id}" aria-label="Explore ${category.brand}">
        <span class="family-card-top"><span>0${index + 1} / 07</span><span>${String(count).padStart(2, "0")} products</span></span>
        <span><h3>${category.brand}</h3><p>${category.description}</p></span>
        <span class="family-card-footer"><span>${category.title}</span><span>Explore →</span></span>
      </button>`;
    }).join("");
  }

  function renderProducts() {
    const visible = getVisibleProducts();
    const hasFilters = state.category !== "all" || state.status !== "all" || state.query.trim() !== "";
    elements.count.textContent = `${visible.length} of ${products.length} products`;
    elements.reset.hidden = !hasFilters;
    elements.empty.hidden = visible.length !== 0;
    elements.list.hidden = visible.length === 0;

    elements.filters.querySelectorAll("[data-filter]").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.filter === state.category));
    });

    elements.list.innerHTML = visible.map(product => {
      const originalIndex = products.indexOf(product) + 1;
      const category = categoryById[product.category];
      const saved = state.shortlist.has(product.id);
      return `<article class="product-row">
        <span class="product-number">${String(originalIndex).padStart(2, "0")}</span>
        <button class="product-image-button" type="button" data-details="${product.id}" aria-label="View ${product.name} details">
          <img class="product-thumbnail" src="./assets/${product.id}.webp" alt="${product.name} interface concept" width="1200" height="800" loading="lazy" decoding="async">
        </button>
        <div class="product-name-wrap">
          <h3 class="product-name">${product.name}</h3>
          ${product.alias ? `<span class="product-alias">${product.alias}</span>` : ""}
          <span class="badge ${product.status === "launch" ? "badge-launch" : "badge-soon"}">${product.status === "launch" ? "First launch" : "Coming soon"}</span>
        </div>
        <p class="product-description">${product.description}</p>
        <span class="product-family">${category.brand}</span>
        <button class="detail-button" type="button" data-details="${product.id}" aria-label="View ${product.name} details">Details <span aria-hidden="true">→</span></button>
        <button class="save-button" type="button" data-shortlist="${product.id}" aria-pressed="${saved}" aria-label="${saved ? "Remove" : "Add"} ${product.name} ${saved ? "from" : "to"} shortlist" title="${saved ? "Remove from" : "Add to"} shortlist">${bookmarkIcon()}</button>
      </article>`;
    }).join("");
  }

  function updateShortlistUI() {
    document.querySelectorAll("[data-shortlist-count]").forEach(element => {
      element.textContent = state.shortlist.size;
    });

    document.querySelectorAll("button[data-shortlist]").forEach(button => {
      const product = productById[button.dataset.shortlist];
      if (!product) return;
      const saved = state.shortlist.has(product.id);
      button.setAttribute("aria-pressed", String(saved));
      if (button.classList.contains("save-button")) {
        button.setAttribute("aria-label", `${saved ? "Remove" : "Add"} ${product.name} ${saved ? "from" : "to"} shortlist`);
        button.title = `${saved ? "Remove from" : "Add to"} shortlist`;
      }
    });

    if (elements.productDialog.open) {
      const id = elements.dialogShortlist.dataset.shortlist;
      const saved = state.shortlist.has(id);
      const product = productById[id];
      elements.dialogShortlist.textContent = saved ? "Remove from shortlist" : "Add to shortlist";
      elements.dialogShortlist.setAttribute("aria-label", `${saved ? "Remove" : "Add"} ${product.name} ${saved ? "from" : "to"} shortlist`);
    }

    if (elements.shortlistDialog.open) renderShortlist();
  }

  function toggleShortlist(id) {
    const product = productById[id];
    if (!product) return;
    const adding = !state.shortlist.has(id);
    if (adding) state.shortlist.add(id);
    else state.shortlist.delete(id);
    saveShortlist();
    updateShortlistUI();
    showToast(`${product.name} ${adding ? "added to" : "removed from"} your shortlist.`);
  }

  function openProduct(id) {
    const product = productById[id];
    if (!product) return;
    const category = categoryById[product.category];
    elements.dialogFamily.textContent = category.brand;
    elements.dialogImage.src = `./assets/${product.id}.webp`;
    elements.dialogImage.alt = `${product.name} interface concept`;
    elements.dialogName.textContent = product.name;
    elements.dialogDescription.textContent = product.description;
    elements.dialogStatus.textContent = product.status === "launch" ? "First launch" : "Coming soon";
    elements.dialogAlias.hidden = !product.alias;
    elements.dialogAlias.textContent = product.alias ? `Portfolio name: ${product.alias}` : "";
    elements.dialogShortlist.dataset.shortlist = id;
    elements.dialogShortlist.textContent = state.shortlist.has(id) ? "Remove from shortlist" : "Add to shortlist";

    const related = products.filter(item => item.category === product.category && item.id !== product.id);
    elements.related.innerHTML = related.map(item => `<button class="related-button" type="button" data-details="${item.id}">${item.name}</button>`).join("");

    if (elements.shortlistDialog.open) elements.shortlistDialog.close();
    if (!elements.productDialog.open) elements.productDialog.showModal();
    elements.productDialog.scrollTop = 0;
    updateShortlistUI();
  }

  function renderShortlist() {
    const savedProducts = products.filter(product => state.shortlist.has(product.id));
    const hasProducts = savedProducts.length > 0;
    elements.copyShortlist.disabled = !hasProducts;
    elements.downloadShortlist.disabled = !hasProducts;
    elements.clearShortlist.disabled = !hasProducts;

    if (!hasProducts) {
      elements.shortlistContent.innerHTML = `<div class="shortlist-empty"><h3>Nothing saved yet.</h3><p>Use the bookmark beside any product to build a focused list. Your selection stays in this browser.</p></div>`;
      return;
    }

    elements.shortlistContent.innerHTML = savedProducts.map(product => {
      const category = categoryById[product.category];
      return `<div class="shortlist-item">
        <button type="button" data-details="${product.id}" aria-label="View ${product.name} details">
          <img class="shortlist-thumb" src="./assets/${product.id}.webp" alt="" width="1200" height="800" loading="lazy" decoding="async">
          <span><span class="item-family">${category.brand}</span><span class="item-name">${product.name}</span></span>
        </button>
        <button class="save-button" type="button" data-shortlist="${product.id}" aria-pressed="true" aria-label="Remove ${product.name} from shortlist" title="Remove from shortlist">${bookmarkIcon()}</button>
      </div>`;
    }).join("");
  }

  function openShortlist() {
    if (elements.productDialog.open) elements.productDialog.close();
    renderShortlist();
    if (!elements.shortlistDialog.open) elements.shortlistDialog.showModal();
  }

  function resetFilters() {
    state.query = "";
    state.category = "all";
    state.status = "all";
    elements.search.value = "";
    renderStatusFilters();
    renderFilters();
    renderProducts();
  }

  function jumpToFamily(id) {
    if (!categoryById[id]) return;
    state.category = id;
    state.query = "";
    elements.search.value = "";
    renderProducts();
    document.getElementById("portfolio").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function shortlistText() {
    const savedProducts = products.filter(product => state.shortlist.has(product.id));
    const lines = savedProducts.map((product, index) => {
      const category = categoryById[product.category];
      return `${index + 1}. ${product.name} — ${category.brand}\n   ${product.description}`;
    });
    return `VoiceMatrix product shortlist\n${savedProducts.length} product${savedProducts.length === 1 ? "" : "s"}\n\n${lines.join("\n\n")}\n`;
  }

  async function copyShortlist() {
    if (!state.shortlist.size) return;
    const text = shortlistText();
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const textarea = document.createElement("textarea");
        textarea.value = text;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        const copied = document.execCommand("copy");
        textarea.remove();
        if (!copied) throw new Error("Copy unavailable");
      }
      showToast("Shortlist copied to your clipboard.");
    } catch {
      showToast("Copy is unavailable here. Download the list instead.");
    }
  }

  function downloadShortlist() {
    if (!state.shortlist.size) return;
    const blob = new Blob([shortlistText()], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "VoiceMatrix-product-shortlist.txt";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    showToast("Shortlist downloaded.");
  }

  document.addEventListener("click", event => {
    const detailsButton = event.target.closest("[data-details]");
    const shortlistButton = event.target.closest("button[data-shortlist]");
    const filterButton = event.target.closest("[data-filter]");
    const statusButton = event.target.closest("[data-status-filter]");
    const familyJump = event.target.closest("[data-family-jump]");

    if (detailsButton) openProduct(detailsButton.dataset.details);
    else if (shortlistButton) toggleShortlist(shortlistButton.dataset.shortlist);
    else if (statusButton) {
      state.status = statusButton.dataset.statusFilter;
      renderStatusFilters();
      renderProducts();
    }
    else if (filterButton) {
      state.category = filterButton.dataset.filter;
      renderFilters();
      renderProducts();
    }
    else if (familyJump) jumpToFamily(familyJump.dataset.familyJump);
    else if (event.target.closest("[data-open-shortlist]")) openShortlist();
    else if (event.target.closest("[data-close-product]")) elements.productDialog.close();
    else if (event.target.closest("[data-close-shortlist]")) elements.shortlistDialog.close();
  });

  elements.search.addEventListener("input", event => {
    state.query = event.target.value;
    renderProducts();
  });

  elements.sort.addEventListener("change", event => {
    state.sort = event.target.value;
    renderProducts();
  });

  elements.reset.addEventListener("click", resetFilters);
  elements.emptyReset.addEventListener("click", resetFilters);
  elements.copyShortlist.addEventListener("click", copyShortlist);
  elements.downloadShortlist.addEventListener("click", downloadShortlist);
  elements.clearShortlist.addEventListener("click", () => {
    state.shortlist.clear();
    saveShortlist();
    updateShortlistUI();
    renderProducts();
    showToast("Shortlist cleared.");
  });

  [elements.productDialog, elements.shortlistDialog].forEach(dialog => {
    dialog.addEventListener("click", event => {
      if (event.target === dialog) dialog.close();
    });
  });

  document.addEventListener("keydown", event => {
    const target = event.target;
    const isTyping = target instanceof HTMLInputElement || target instanceof HTMLTextAreaElement || target instanceof HTMLSelectElement || target.isContentEditable;
    if (event.key === "/" && !isTyping && !elements.productDialog.open && !elements.shortlistDialog.open) {
      event.preventDefault();
      elements.search.focus();
      elements.search.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  });

  window.addEventListener("scroll", () => {
    elements.header.classList.toggle("scrolled", window.scrollY > 12);
  }, { passive: true });

  renderHeroMap();
  renderMosaic();
  renderFilters();
  renderStatusFilters();
  renderFamilyGrid();
  renderStats();
  renderLaunchGrid();
  renderSoonGrid();
  renderEcosystem();
  setHeroCopy();
  renderProducts();
  updateShortlistUI();
})();
