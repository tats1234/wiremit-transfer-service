const $ = (id) => document.getElementById(id);
const money = (n) => new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"}).format(Number(n));
const feeFor = (amount) => Math.max(Math.round(Number(amount)*0.03*100)/100,2);
function updatePreview(){
  const amount=Number($("amount").value)||0, fee=feeFor(amount);
  $("fee").textContent=money(fee); $("total").textContent=money(amount+fee);
}
$("amount").addEventListener("input",updatePreview);
$("status-filter").addEventListener("change",loadTransfers);
$("customer").addEventListener("change",()=>{
  // The UI only offers recipients belonging to the selected sample customer.
  const options={1:[[1,"Mary"],[2,"James"]],2:[[3,"David"]],3:[[4,"Grace"]]};
  $("recipient").innerHTML=options[$("customer").value].map(([id,name])=>`<option value="${id}">${id} · ${name}</option>`).join("");
});
async function loadTransfers(){
  const status=$("status-filter").value;
  const customer=$("customer").value;
  try{
    const url=`/customers/${customer}/transfers${status?`?status=${encodeURIComponent(status)}`:""}`;
    const response=await fetch(url);
    const data=await response.json();
    if(!response.ok) throw new Error(data.error||"Could not load transfers");
    const rows=data.transfers;
    $("transfer-rows").innerHTML=rows.length?rows.map(t=>`
      <tr><td><b>${escapeHtml(t.recipientName||"Recipient")}</b><span class="subline">#${t.id} · ${new Date(t.createdAt).toLocaleString()}</span></td>
      <td><b>${money(t.amount)}</b><span class="subline">Fee ${money(t.fee)}</span></td>
      <td><span class="pill ${t.status}">${t.status}</span></td>
      <td>${t.status==="PENDING"?`<button class="cancel-btn" onclick="cancelTransfer(${t.id})">Cancel</button>`:""}</td></tr>`).join(""):`<tr><td colspan="4" class="empty">No transfers found.</td></tr>`;
    $("list-caption").textContent=`${rows.length} result${rows.length===1?"":"s"}`;
    // Stats use this customer's complete history, not the selected filter.
    const all=await fetch(`/customers/${customer}/transfers`).then(r=>r.json());
    $("total-count").textContent=all.transfers.length;
    $("pending-count").textContent=all.transfers.filter(t=>t.status==="PENDING").length;
    $("paid-volume").textContent=money(all.transfers.filter(t=>t.status==="PAID").reduce((s,t)=>s+Number(t.amount),0));
  }catch(e){$("transfer-rows").innerHTML=`<tr><td colspan="4" class="empty">${escapeHtml(e.message)}</td></tr>`;}
}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function cancelTransfer(id){
  if(!confirm(`Cancel pending transfer #${id}?`))return;
  const r=await fetch(`/transfers/${id}/cancel`,{method:"PATCH"});
  const d=await r.json(); $("form-message").textContent=r.ok?"Transfer cancelled.":(d.error||"Cancellation failed.");
  await loadTransfers();
}
$("transfer-form").addEventListener("submit",async e=>{
  e.preventDefault();
  const payload={customerId:Number($("customer").value),recipientId:Number($("recipient").value),amount:$("amount").value};
  const r=await fetch("/transfers",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  const d=await r.json();
  $("form-message").textContent=r.ok?`Transfer #${d.transfer.id} created successfully.`:(d.error||"Could not create transfer.");
  if(r.ok){$("amount").value="";updatePreview();await loadTransfers();}
});
async function checkHealth(){
  try{const r=await fetch("/health");const d=await r.json();$("health-status").textContent=d.status==="ok"?"Online":"Unavailable";}
  catch{$("health-status").textContent="Offline";}
}
checkHealth();loadTransfers();updatePreview();
