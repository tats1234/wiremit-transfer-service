const $ = (id) => document.getElementById(id);
const recipients = {
  1: [[1, "Mary"], [2, "James"]],
  2: [[3, "David"]],
  3: [[4, "Grace"]],
};

const money = (amount) => `$${Number(amount).toFixed(2)}`;
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[char]));

function feeFor(amount) {
  const cents = Math.round(Number(amount) * 100);
  return Math.max(200, Math.floor((cents * 3 + 50) / 100));
}

function updateReceipt() {
  const amount = Number($("amount").value);
  const valid = Number.isFinite(amount) && amount >= 10 && amount <= 1000;
  const fee = valid ? feeFor(amount) / 100 : 0;

  $("amount-total").textContent = money(valid ? amount : 0);
  $("fee-total").textContent = money(fee);
  $("pay-total").textContent = money(valid ? amount + fee : 0);
  $("send").disabled = !valid || !$("recipient").value;
}

function showMessage(text, kind = "") {
  $("message").textContent = text;
  $("message").className = `message ${kind}`;
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed. Try again.");
  return data;
}

function loadRecipients() {
  $("recipient").innerHTML = recipients[$("customer").value]
    .map(([id, name]) => `<option value="${id}">${name}</option>`)
    .join("");
  updateReceipt();
  loadTransfers();
}

async function loadTransfers() {
  const customer = $("customer").value;
  const status = $("status-filter").value;
  const filter = status ? `?status=${encodeURIComponent(status)}` : "";

  try {
    const data = await api(`/customers/${customer}/transfers${filter}`);
    $("transfers").innerHTML = data.transfers.length
      ? data.transfers.map((item) => `
          <li class="transfer">
            <span class="transfer-name">${escapeHtml(item.recipientName)}</span>
            <span class="status ${item.status}">${item.status}</span>
            <small>$${item.amount} + $${item.fee} fee · ${new Date(item.createdAt).toLocaleString()}</small>
            ${item.status === "PENDING"
              ? `<button class="cancel" data-id="${item.id}">Cancel transfer</button>`
              : "<span></span>"}
          </li>`).join("")
      : '<li class="empty">No transfers yet. Create one to get started.</li>';
  } catch (error) {
    $("transfers").innerHTML = `<li class="empty">${escapeHtml(error.message)}</li>`;
  }
}

$("customer").addEventListener("change", loadRecipients);
$("recipient").addEventListener("change", updateReceipt);
$("amount").addEventListener("input", updateReceipt);
$("status-filter").addEventListener("change", loadTransfers);

$("transfer-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("send").disabled = true;

  try {
    const data = await api("/transfers", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        customerId: Number($("customer").value),
        recipientId: Number($("recipient").value),
        amount: $("amount").value,
      }),
    });
    showMessage(`Transfer #${data.transfer.id} created. Total: ${money(data.transfer.total)}.`, "success");
    $("amount").value = "";
    updateReceipt();
    loadTransfers();
  } catch (error) {
    showMessage(error.message, "error");
    $("send").disabled = false;
  }
});

$("transfers").addEventListener("click", async (event) => {
  const id = event.target.dataset.id;
  if (!id) return;

  try {
    await api(`/transfers/${id}/cancel`, { method: "PATCH" });
    showMessage(`Transfer #${id} cancelled.`, "success");
    loadTransfers();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

loadRecipients();
