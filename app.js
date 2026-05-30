const LOW_STOCK_LIMIT = 10;
const API_BASE =
  window.location.protocol === "file:" ? "http://localhost:8080/api/items" : "/api/items";

const elements = {
  form: document.querySelector("#itemForm"),
  itemId: document.querySelector("#itemId"),
  name: document.querySelector("#name"),
  category: document.querySelector("#category"),
  spec: document.querySelector("#spec"),
  quantity: document.querySelector("#quantity"),
  price: document.querySelector("#price"),
  location: document.querySelector("#location"),
  image: document.querySelector("#image"),
  notes: document.querySelector("#notes"),
  preview: document.querySelector("#imagePreview"),
  resetButton: document.querySelector("#resetButton"),
  newItemButton: document.querySelector("#newItemButton"),
  search: document.querySelector("#searchInput"),
  filters: document.querySelectorAll("[data-filter]"),
  table: document.querySelector("#itemsTable"),
  empty: document.querySelector("#emptyState"),
  metricTypes: document.querySelector("#metricTypes"),
  metricQuantity: document.querySelector("#metricQuantity"),
  metricValue: document.querySelector("#metricValue"),
  metricLow: document.querySelector("#metricLow"),
};

let items = [];
let imageData = "";
let activeFilter = "all";

function formatCurrency(value) {
  return new Intl.NumberFormat("zh-CN", {
    style: "currency",
    currency: "CNY",
  }).format(value);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function apiFetch(url, options = {}) {
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ message: "接口请求失败" }));
    throw new Error(error.message || "接口请求失败");
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

async function loadItemsFromApi() {
  const params = new URLSearchParams();
  const keyword = elements.search.value.trim();
  if (keyword) {
    params.set("keyword", keyword);
  }
  if (activeFilter === "low") {
    params.set("lowStockOnly", "true");
  }

  const query = params.toString() ? `?${params}` : "";
  items = await apiFetch(`${API_BASE}${query}`);
  render();
}

function renderMetrics() {
  const totalQuantity = items.reduce((sum, item) => sum + Number(item.quantity), 0);
  const totalValue = items.reduce(
    (sum, item) => sum + Number(item.quantity) * Number(item.price),
    0
  );
  const lowStock = items.filter((item) => Number(item.quantity) <= LOW_STOCK_LIMIT).length;

  elements.metricTypes.textContent = items.length;
  elements.metricQuantity.textContent = totalQuantity;
  elements.metricValue.textContent = formatCurrency(totalValue);
  elements.metricLow.textContent = lowStock;
}

function getVisibleItems() {
  return items
    .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt));
}

function renderTable() {
  const visibleItems = getVisibleItems();
  elements.table.innerHTML = visibleItems
    .map((item) => {
      const isLow = Number(item.quantity) <= LOW_STOCK_LIMIT;
      const image = item.image
        ? `<img src="${item.image}" alt="${escapeHtml(item.name)}" />`
        : "<span>无图</span>";

      return `
        <tr>
          <td><div class="thumb">${image}</div></td>
          <td>
            <div class="item-name">${escapeHtml(item.name)}</div>
            <div class="item-meta">${escapeHtml(item.category)} / ${escapeHtml(item.spec || "未填规格")}</div>
            ${item.notes ? `<div class="item-notes">${escapeHtml(item.notes)}</div>` : ""}
          </td>
          <td><span class="qty ${isLow ? "low" : ""}">${Number(item.quantity)}</span></td>
          <td>${formatCurrency(Number(item.price))}</td>
          <td>${escapeHtml(item.location)}</td>
          <td>
            <div class="actions">
              <button class="icon-action" type="button" data-edit="${item.id}" title="编辑">编辑</button>
              <button class="icon-action danger" type="button" data-delete="${item.id}" title="删除">删除</button>
            </div>
          </td>
        </tr>
      `;
    })
    .join("");

  elements.empty.style.display = visibleItems.length ? "none" : "flex";
}

function renderPreview() {
  elements.preview.innerHTML = imageData
    ? `<img src="${imageData}" alt="商品图片预览" />`
    : "<span>暂无图片</span>";
}

function render() {
  renderMetrics();
  renderTable();
  renderPreview();
}

function resetForm() {
  elements.form.reset();
  elements.itemId.value = "";
  imageData = "";
  elements.quantity.value = 0;
  elements.price.value = 0;
  renderPreview();
  elements.name.focus();
}

function fillForm(item) {
  elements.itemId.value = item.id;
  elements.name.value = item.name;
  elements.category.value = item.category;
  elements.spec.value = item.spec;
  elements.quantity.value = item.quantity;
  elements.price.value = item.price;
  elements.location.value = item.location;
  elements.notes.value = item.notes;
  imageData = item.image || "";
  renderPreview();
  elements.name.focus();
}

async function upsertItem(event) {
  event.preventDefault();

  const id = elements.itemId.value;
  const nextItem = {
    name: elements.name.value.trim(),
    category: elements.category.value,
    spec: elements.spec.value.trim(),
    quantity: Number(elements.quantity.value),
    price: Number(elements.price.value),
    location: elements.location.value.trim(),
    image: imageData,
    notes: elements.notes.value.trim(),
  };

  try {
    if (id) {
      await apiFetch(`${API_BASE}/${id}`, {
        method: "PUT",
        body: JSON.stringify(nextItem),
      });
    } else {
      await apiFetch(API_BASE, {
        method: "POST",
        body: JSON.stringify(nextItem),
      });
    }

    resetForm();
    await loadItemsFromApi();
  } catch (error) {
    window.alert(error.message);
  }
}

function handleImageUpload(event) {
  const file = event.target.files[0];
  if (!file) {
    return;
  }

  const reader = new FileReader();
  reader.addEventListener("load", () => {
    imageData = reader.result;
    renderPreview();
  });
  reader.readAsDataURL(file);
}

async function handleTableClick(event) {
  const editId = event.target.dataset.edit;
  const deleteId = event.target.dataset.delete;

  if (editId) {
    const item = items.find((entry) => String(entry.id) === editId);
    if (item) {
      fillForm(item);
    }
  }

  if (deleteId) {
    const item = items.find((entry) => String(entry.id) === deleteId);
    const confirmed = window.confirm(`确定删除「${item?.name || "该商品"}」吗？`);
    if (confirmed) {
      try {
        await apiFetch(`${API_BASE}/${deleteId}`, { method: "DELETE" });
        await loadItemsFromApi();
      } catch (error) {
        window.alert(error.message);
      }
    }
  }
}

function setFilter(event) {
  const button = event.target.closest("[data-filter]");
  if (!button) {
    return;
  }

  activeFilter = button.dataset.filter;
  elements.filters.forEach((filterButton) => {
    filterButton.classList.toggle("active", filterButton === button);
  });
  loadItemsFromApi().catch((error) => window.alert(error.message));
}

elements.form.addEventListener("submit", upsertItem);
elements.image.addEventListener("change", handleImageUpload);
elements.resetButton.addEventListener("click", resetForm);
elements.newItemButton.addEventListener("click", resetForm);
elements.search.addEventListener("input", () => {
  loadItemsFromApi().catch((error) => window.alert(error.message));
});
document.querySelector(".segmented").addEventListener("click", setFilter);
elements.table.addEventListener("click", handleTableClick);

resetForm();
loadItemsFromApi().catch((error) => {
  elements.empty.style.display = "flex";
  elements.empty.innerHTML = `
    <strong>后端服务未连接</strong>
    <span>${escapeHtml(error.message)}。请先启动 Spring Boot 服务。</span>
  `;
});
