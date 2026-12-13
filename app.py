"""
app.py - Flask Web Application for Smart Expense Tracker
Run: python app.py  →  http://localhost:5000
"""

from flask import Flask, render_template_string, request, jsonify, redirect, url_for
from datetime import datetime, date
import database as db

app = Flask(__name__)
db.init_db()

# ─────────────────────────── HTML TEMPLATE ─────────────────────────
HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Smart Expense Tracker</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet"/>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
:root{
  --bg:#0f0f13; --surface:#18181f; --surface2:#21212d; --border:#2a2a38;
  --accent:#7c6af7; --accent2:#f97316; --green:#22c55e; --red:#ef4444;
  --yellow:#f59e0b; --text:#e8e8f0; --muted:#6b6b80; --radius:14px;
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:'DM Sans',sans-serif;min-height:100vh}
h1,h2,h3,h4{font-family:'Syne',sans-serif}

/* NAV */
nav{background:var(--surface);border-bottom:1px solid var(--border);padding:0 2rem;display:flex;align-items:center;gap:2rem;position:sticky;top:0;z-index:100}
.logo{font-family:'Syne',sans-serif;font-size:1.25rem;font-weight:800;color:var(--accent);padding:1rem 0;white-space:nowrap}
.logo span{color:var(--accent2)}
.nav-links{display:flex;gap:.25rem;flex:1;overflow-x:auto}
.nav-links a{color:var(--muted);text-decoration:none;padding:.7rem 1rem;border-radius:8px;font-size:.875rem;font-weight:500;white-space:nowrap;transition:.2s}
.nav-links a:hover,.nav-links a.active{background:var(--surface2);color:var(--text)}
.month-picker{margin-left:auto;display:flex;align-items:center;gap:.5rem}
.month-picker input{background:var(--surface2);border:1px solid var(--border);color:var(--text);padding:.45rem .9rem;border-radius:8px;font-family:'DM Sans',sans-serif}

/* LAYOUT */
.main{padding:2rem;max-width:1400px;margin:0 auto}
.page{display:none}.page.active{display:block}

/* CARDS */
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:1.5rem}
.cards-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin-bottom:2rem}
.stat-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:1.5rem;position:relative;overflow:hidden}
.stat-card::before{content:'';position:absolute;inset:0;background:linear-gradient(135deg,var(--c1,.2)0%,transparent 60%);opacity:.08}
.stat-card.inc{--c1:var(--green)}
.stat-card.exp{--c1:var(--red)}
.stat-card.sav{--c1:var(--accent)}
.stat-card h4{font-size:.75rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);margin-bottom:.5rem}
.stat-card .amount{font-family:'Syne',sans-serif;font-size:1.75rem;font-weight:800}
.stat-card .amount.green{color:var(--green)}
.stat-card .amount.red{color:var(--red)}
.stat-card .amount.purple{color:var(--accent)}
.stat-card .sub{font-size:.8rem;color:var(--muted);margin-top:.25rem}

/* TABLE */
.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:.875rem}
th{text-align:left;padding:.75rem 1rem;color:var(--muted);font-size:.75rem;text-transform:uppercase;letter-spacing:.05em;border-bottom:1px solid var(--border)}
td{padding:.75rem 1rem;border-bottom:1px solid var(--border)20}
tr:last-child td{border-bottom:none}
tr:hover td{background:var(--surface2)50}
.badge{display:inline-flex;align-items:center;gap:.3rem;padding:.2rem .6rem;border-radius:20px;font-size:.75rem;font-weight:500;background:var(--surface2);border:1px solid var(--border)}

/* FORMS */
.form-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem}
.field{display:flex;flex-direction:column;gap:.4rem}
.field label{font-size:.8rem;color:var(--muted);font-weight:500}
.field input,.field select,.field textarea{background:var(--surface2);border:1px solid var(--border);color:var(--text);padding:.65rem 1rem;border-radius:10px;font-family:'DM Sans',sans-serif;font-size:.875rem;transition:.2s}
.field input:focus,.field select:focus,.field textarea:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px #7c6af720}
.field textarea{resize:vertical;min-height:80px}

/* BUTTONS */
.btn{display:inline-flex;align-items:center;gap:.4rem;padding:.65rem 1.25rem;border-radius:10px;border:none;font-family:'DM Sans',sans-serif;font-weight:500;cursor:pointer;transition:.2s;font-size:.875rem}
.btn-primary{background:var(--accent);color:#fff}
.btn-primary:hover{background:#6a59e0;transform:translateY(-1px)}
.btn-danger{background:#ef444420;color:var(--red);border:1px solid #ef444440}
.btn-danger:hover{background:#ef444430}
.btn-sm{padding:.4rem .8rem;font-size:.8rem}
.btn-row{display:flex;gap:.75rem;flex-wrap:wrap;margin-top:1.25rem}

/* CHARTS */
.charts-grid{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-top:1.5rem}
@media(max-width:900px){.charts-grid{grid-template-columns:1fr}}
.chart-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:1.5rem}
.chart-card h3{font-size:1rem;margin-bottom:1.25rem;color:var(--text)}

/* PROGRESS BAR */
.progress-wrap{margin:.5rem 0}
.progress-label{display:flex;justify-content:space-between;font-size:.8rem;margin-bottom:.3rem;color:var(--muted)}
.progress-bar-bg{height:8px;background:var(--surface2);border-radius:4px;overflow:hidden}
.progress-bar-fill{height:100%;border-radius:4px;transition:width .5s}

/* TOAST */
#toast{position:fixed;bottom:2rem;right:2rem;background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:1rem 1.5rem;font-size:.875rem;z-index:999;transform:translateY(100px);opacity:0;transition:.3s;max-width:320px}
#toast.show{transform:translateY(0);opacity:1}
#toast.success{border-color:var(--green)40;background:#22c55e10}
#toast.error{border-color:var(--red)40;background:#ef444410}

/* MODAL */
.modal-overlay{position:fixed;inset:0;background:#00000080;backdrop-filter:blur(4px);z-index:200;display:none;align-items:center;justify-content:center}
.modal-overlay.open{display:flex}
.modal{background:var(--surface);border:1px solid var(--border);border-radius:20px;padding:2rem;width:min(520px,95vw);max-height:90vh;overflow-y:auto}
.modal h2{font-size:1.25rem;margin-bottom:1.5rem}
.modal-close{float:right;background:var(--surface2);border:none;color:var(--muted);font-size:1.2rem;cursor:pointer;padding:.3rem .7rem;border-radius:8px}

/* MISC */
.section-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:1.25rem}
.section-head h2{font-size:1.25rem}
.empty{padding:3rem;text-align:center;color:var(--muted);font-size:.9rem}
.divider{height:1px;background:var(--border);margin:1.5rem 0}
.tag{display:inline-block;padding:.15rem .5rem;border-radius:6px;font-size:.75rem;font-weight:500}
.tag.cash{background:#22c55e20;color:var(--green)}
.tag.card{background:#3b82f620;color:#60a5fa}
.tag.upi{background:#a855f720;color:#c084fc}
.tag.nb{background:#f59e0b20;color:var(--yellow)}
</style>
</head>
<body>

<nav>
  <div class="logo">💸 Expense<span>Tracker</span></div>
  <div class="nav-links">
    <a href="#" class="active" onclick="showPage('dashboard',this)">🏠 Dashboard</a>
    <a href="#" onclick="showPage('expenses',this)">📋 Expenses</a>
    <a href="#" onclick="showPage('income',this)">💰 Income</a>
    <a href="#" onclick="showPage('budgets',this)">🎯 Budgets</a>
    <a href="#" onclick="showPage('analytics',this)">📈 Analytics</a>
    <a href="#" onclick="showPage('categories',this)">🏷 Categories</a>
  </div>
  <div class="month-picker">
    <input type="month" id="globalMonth" value="{{ current_month }}"/>
  </div>
</nav>

<div class="main">

<!-- DASHBOARD -->
<div id="page-dashboard" class="page active">
  <div class="cards-row" id="summaryCards"></div>
  <div class="charts-grid">
    <div class="chart-card"><h3>💰 Spending by Category</h3><canvas id="catChart" height="220"></canvas></div>
    <div class="chart-card"><h3>📅 Daily Spending</h3><canvas id="dailyChart" height="220"></canvas></div>
  </div>
  <div class="divider"></div>
  <div class="card">
    <div class="section-head"><h2>🏆 Top Expenses This Month</h2></div>
    <div class="table-wrap"><table id="topTable"><thead><tr><th>Title</th><th>Category</th><th>Date</th><th>Amount</th></tr></thead><tbody></tbody></table></div>
  </div>
</div>

<!-- EXPENSES PAGE -->
<div id="page-expenses" class="page">
  <div class="section-head">
    <h2>📋 Expenses</h2>
    <button class="btn btn-primary" onclick="openModal('expenseModal')">➕ Add Expense</button>
  </div>
  <div class="card">
    <div style="margin-bottom:1rem;display:flex;gap:.5rem;align-items:center">
      <input id="searchInput" placeholder="🔍 Search expenses…" style="background:var(--surface2);border:1px solid var(--border);color:var(--text);padding:.55rem 1rem;border-radius:10px;font-family:inherit;flex:1" oninput="filterExpenses()"/>
    </div>
    <div class="table-wrap">
      <table id="expTable">
        <thead><tr><th>#</th><th>Date</th><th>Title</th><th>Category</th><th>Payment</th><th>Note</th><th>Amount</th><th></th></tr></thead>
        <tbody></tbody>
      </table>
    </div>
  </div>
</div>

<!-- INCOME PAGE -->
<div id="page-income" class="page">
  <div class="section-head">
    <h2>💰 Income</h2>
    <button class="btn btn-primary" onclick="openModal('incomeModal')">➕ Add Income</button>
  </div>
  <div class="card">
    <div class="table-wrap">
      <table id="incTable">
        <thead><tr><th>#</th><th>Date</th><th>Title</th><th>Source</th><th>Note</th><th>Amount</th><th></th></tr></thead>
        <tbody></tbody>
      </table>
    </div>
  </div>
</div>

<!-- BUDGETS PAGE -->
<div id="page-budgets" class="page">
  <div class="section-head">
    <h2>🎯 Budget Planner</h2>
    <button class="btn btn-primary" onclick="openModal('budgetModal')">➕ Set Budget</button>
  </div>
  <div id="budgetList"></div>
</div>

<!-- ANALYTICS PAGE -->
<div id="page-analytics" class="page">
  <h2 style="margin-bottom:1.5rem">📈 Yearly Analytics</h2>
  <div class="card" style="margin-bottom:1.5rem">
    <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1.25rem">
      <h3 style="font-size:1rem">Monthly Trend</h3>
      <input type="number" id="yearPicker" value="{{ current_year }}" min="2000" max="2099" style="background:var(--surface2);border:1px solid var(--border);color:var(--text);padding:.4rem .8rem;border-radius:8px;width:90px" onchange="loadTrend()"/>
    </div>
    <canvas id="trendChart" height="100"></canvas>
  </div>
</div>

<!-- CATEGORIES PAGE -->
<div id="page-categories" class="page">
  <div class="section-head">
    <h2>🏷 Categories</h2>
    <button class="btn btn-primary" onclick="openModal('catModal')">➕ Add Category</button>
  </div>
  <div class="cards-row" id="catGrid"></div>
</div>

</div><!-- .main -->

<!-- MODALS -->
<div class="modal-overlay" id="expenseModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('expenseModal')">✕</button>
    <h2>➕ Add Expense</h2>
    <div class="form-grid">
      <div class="field" style="grid-column:1/-1"><label>Title *</label><input id="eTitle" placeholder="e.g. Lunch at Saravana Bhavan"/></div>
      <div class="field"><label>Amount (₹) *</label><input id="eAmount" type="number" step="0.01" placeholder="0.00"/></div>
      <div class="field"><label>Category *</label><select id="eCat"></select></div>
      <div class="field"><label>Date *</label><input id="eDate" type="date"/></div>
      <div class="field"><label>Payment Mode</label><select id="eMode"><option>Cash</option><option>Card</option><option>UPI</option><option>Net Banking</option></select></div>
      <div class="field" style="grid-column:1/-1"><label>Note</label><textarea id="eNote" placeholder="Optional note…"></textarea></div>
    </div>
    <div class="btn-row"><button class="btn btn-primary" onclick="submitExpense()">💾 Save Expense</button></div>
  </div>
</div>

<div class="modal-overlay" id="incomeModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('incomeModal')">✕</button>
    <h2>💰 Add Income</h2>
    <div class="form-grid">
      <div class="field" style="grid-column:1/-1"><label>Title *</label><input id="iTitle" placeholder="e.g. Monthly Salary"/></div>
      <div class="field"><label>Amount (₹) *</label><input id="iAmount" type="number" step="0.01"/></div>
      <div class="field"><label>Date *</label><input id="iDate" type="date"/></div>
      <div class="field"><label>Source</label><select id="iSource"><option>Salary</option><option>Freelance</option><option>Business</option><option>Investment</option><option>Gift</option><option>Other</option></select></div>
      <div class="field" style="grid-column:1/-1"><label>Note</label><textarea id="iNote"></textarea></div>
    </div>
    <div class="btn-row"><button class="btn btn-primary" onclick="submitIncome()">💾 Save Income</button></div>
  </div>
</div>

<div class="modal-overlay" id="budgetModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('budgetModal')">✕</button>
    <h2>🎯 Set Budget</h2>
    <div class="form-grid">
      <div class="field"><label>Category *</label><select id="bCat"></select></div>
      <div class="field"><label>Month *</label><input id="bMonth" type="month"/></div>
      <div class="field" style="grid-column:1/-1"><label>Budget Amount (₹) *</label><input id="bAmount" type="number" step="0.01"/></div>
    </div>
    <div class="btn-row"><button class="btn btn-primary" onclick="submitBudget()">💾 Save Budget</button></div>
  </div>
</div>

<div class="modal-overlay" id="catModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('catModal')">✕</button>
    <h2>🏷 Add Category</h2>
    <div class="form-grid">
      <div class="field"><label>Name *</label><input id="cName" placeholder="e.g. Gym"/></div>
      <div class="field"><label>Icon (emoji)</label><input id="cIcon" placeholder="💪" maxlength="4"/></div>
      <div class="field"><label>Color</label><input id="cColor" type="color" value="#6366f1"/></div>
    </div>
    <div class="btn-row"><button class="btn btn-primary" onclick="submitCategory()">💾 Add Category</button></div>
  </div>
</div>

<div id="toast"></div>

<script>
const API = '';
let allExpenses = [];
let catChart, dailyChart, trendChart;

// ── UTILS ──
function fmt(n){return '₹'+Number(n).toLocaleString('en-IN',{minimumFractionDigits:2})}
function toast(msg,type='success'){
  const t=document.getElementById('toast');
  t.textContent=msg; t.className='show '+type;
  setTimeout(()=>t.className='',3000);
}
function openModal(id){
  document.getElementById(id).classList.add('open');
  document.getElementById(id).querySelector('input,select')?.focus();
}
function closeModal(id){document.getElementById(id).classList.remove('open')}
document.querySelectorAll('.modal-overlay').forEach(m=>m.addEventListener('click',e=>{if(e.target===m)m.classList.remove('open')}));

function getMonth(){return document.getElementById('globalMonth').value}
function getYear(){return document.getElementById('yearPicker')?.value||new Date().getFullYear()}
function payTag(mode){const m={'Cash':'cash','Card':'card','UPI':'upi','Net Banking':'nb'};return`<span class="tag ${m[mode]||''}">${mode}</span>`}

// ── PAGE ROUTING ──
function showPage(name,el){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.nav-links a').forEach(a=>a.classList.remove('active'));
  document.getElementById('page-'+name).classList.add('active');
  el.classList.add('active');
  if(name==='dashboard')loadDashboard();
  else if(name==='expenses')loadExpenses();
  else if(name==='income')loadIncome();
  else if(name==='budgets')loadBudgets();
  else if(name==='analytics')loadTrend();
  else if(name==='categories')loadCategories();
}

document.getElementById('globalMonth').addEventListener('change',()=>{
  const active=document.querySelector('.nav-links a.active');
  if(active)active.click();
});

// ── DASHBOARD ──
async function loadDashboard(){
  const m=getMonth();
  const [summary,breakdown,daily,top,cats]=await Promise.all([
    fetch(`/api/summary?month=${m}`).then(r=>r.json()),
    fetch(`/api/breakdown?month=${m}`).then(r=>r.json()),
    fetch(`/api/daily?month=${m}`).then(r=>r.json()),
    fetch(`/api/top?month=${m}`).then(r=>r.json()),
    fetch('/api/categories').then(r=>r.json()),
  ]);

  // Summary cards
  const sc=document.getElementById('summaryCards');
  const net=summary.net_savings;
  sc.innerHTML=`
    <div class="stat-card inc"><h4>Total Income</h4><div class="amount green">${fmt(summary.total_income)}</div><div class="sub">This month</div></div>
    <div class="stat-card exp"><h4>Total Expenses</h4><div class="amount red">${fmt(summary.total_expense)}</div><div class="sub">This month</div></div>
    <div class="stat-card sav"><h4>Net Savings</h4><div class="amount ${net>=0?'green':'red'}">${fmt(net)}</div><div class="sub">${net>=0?'😊 Great saving!':'😬 Over spent'}</div></div>
    <div class="stat-card"><h4>Savings Rate</h4><div class="amount purple">${summary.total_income>0?Math.round(net/summary.total_income*100):0}%</div><div class="sub">Of income saved</div></div>
  `;

  // Category pie
  const catData=breakdown.filter(b=>b.total>0);
  if(catChart)catChart.destroy();
  catChart=new Chart(document.getElementById('catChart'),{
    type:'doughnut',
    data:{
      labels:catData.map(b=>`${b.icon} ${b.name}`),
      datasets:[{data:catData.map(b=>b.total),backgroundColor:catData.map(b=>b.color+'cc'),borderColor:catData.map(b=>b.color),borderWidth:2}]
    },
    options:{plugins:{legend:{position:'right',labels:{color:'#e8e8f0',font:{size:11}}}},cutout:'60%'}
  });

  // Daily bar
  if(dailyChart)dailyChart.destroy();
  dailyChart=new Chart(document.getElementById('dailyChart'),{
    type:'bar',
    data:{
      labels:daily.map(d=>d.date.slice(8)),
      datasets:[{label:'Spending',data:daily.map(d=>d.total),backgroundColor:'#7c6af740',borderColor:'#7c6af7',borderWidth:1,borderRadius:4}]
    },
    options:{plugins:{legend:{display:false}},scales:{x:{ticks:{color:'#6b6b80'}},y:{ticks:{color:'#6b6b80',callback:v=>'₹'+v}}}}
  });

  // Top expenses
  const tb=document.querySelector('#topTable tbody');
  tb.innerHTML=top.map(t=>`<tr><td>${t.icon||'?'} ${t.title}</td><td>${t.category}</td><td>${t.date}</td><td style="color:var(--red);font-weight:600">${fmt(t.amount)}</td></tr>`).join('')||'<tr><td colspan="4" class="empty">No expenses yet.</td></tr>';
}

// ── EXPENSES ──
async function loadExpenses(){
  const m=getMonth();
  const [data,cats]=await Promise.all([
    fetch(`/api/expenses?month=${m}`).then(r=>r.json()),
    fetch('/api/categories').then(r=>r.json()),
  ]);
  allExpenses=data;
  const sel=document.getElementById('eCat');
  sel.innerHTML=cats.map(c=>`<option value="${c.id}">${c.icon} ${c.name}</option>`).join('');
  renderExpTable(data);
}

function renderExpTable(data){
  const tb=document.querySelector('#expTable tbody');
  if(!data.length){tb.innerHTML='<tr><td colspan="8" class="empty">No expenses found.</td></tr>';return}
  tb.innerHTML=data.map((e,i)=>`
    <tr>
      <td>${i+1}</td>
      <td>${e.date}</td>
      <td><strong>${e.title}</strong></td>
      <td><span class="badge">${e.category_icon||'?'} ${e.category_name||'—'}</span></td>
      <td>${payTag(e.payment_mode)}</td>
      <td style="color:var(--muted);font-size:.8rem">${e.note||'—'}</td>
      <td style="color:var(--red);font-weight:700">${fmt(e.amount)}</td>
      <td><button class="btn btn-danger btn-sm" onclick="delExpense(${e.id})">🗑</button></td>
    </tr>`).join('');
}

function filterExpenses(){
  const q=document.getElementById('searchInput').value.toLowerCase();
  renderExpTable(q?allExpenses.filter(e=>e.title.toLowerCase().includes(q)||(e.note||'').toLowerCase().includes(q)):allExpenses);
}

async function delExpense(id){
  if(!confirm('Delete this expense?'))return;
  await fetch(`/api/expenses/${id}`,{method:'DELETE'});
  toast('Expense deleted','error'); loadExpenses();
}

async function submitExpense(){
  const body={title:document.getElementById('eTitle').value,amount:document.getElementById('eAmount').value,category_id:document.getElementById('eCat').value,date:document.getElementById('eDate').value,note:document.getElementById('eNote').value,payment_mode:document.getElementById('eMode').value};
  if(!body.title||!body.amount||!body.date){toast('Fill required fields','error');return}
  const r=await fetch('/api/expenses',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(r.ok){toast('Expense added ✅');closeModal('expenseModal');loadExpenses();loadDashboard()}
  else toast('Error adding expense','error');
}

// ── INCOME ──
async function loadIncome(){
  const m=getMonth();
  const data=await fetch(`/api/income?month=${m}`).then(r=>r.json());
  document.getElementById('iDate').value=new Date().toISOString().slice(0,10);
  const tb=document.querySelector('#incTable tbody');
  if(!data.length){tb.innerHTML='<tr><td colspan="7" class="empty">No income records.</td></tr>';return}
  tb.innerHTML=data.map((r,i)=>`
    <tr>
      <td>${i+1}</td><td>${r.date}</td><td><strong>${r.title}</strong></td>
      <td><span class="badge">💼 ${r.source}</span></td>
      <td style="color:var(--muted);font-size:.8rem">${r.note||'—'}</td>
      <td style="color:var(--green);font-weight:700">${fmt(r.amount)}</td>
      <td><button class="btn btn-danger btn-sm" onclick="delIncome(${r.id})">🗑</button></td>
    </tr>`).join('');
}

async function delIncome(id){
  if(!confirm('Delete income record?'))return;
  await fetch(`/api/income/${id}`,{method:'DELETE'});
  toast('Income deleted','error'); loadIncome();
}

async function submitIncome(){
  const body={title:document.getElementById('iTitle').value,amount:document.getElementById('iAmount').value,date:document.getElementById('iDate').value,source:document.getElementById('iSource').value,note:document.getElementById('iNote').value};
  if(!body.title||!body.amount||!body.date){toast('Fill required fields','error');return}
  const r=await fetch('/api/income',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(r.ok){toast('Income added ✅');closeModal('incomeModal');loadIncome()}
  else toast('Error','error');
}

// ── BUDGETS ──
async function loadBudgets(){
  const m=getMonth();
  const [data,cats]=await Promise.all([fetch(`/api/budgets?month=${m}`).then(r=>r.json()),fetch('/api/categories').then(r=>r.json())]);
  const sel=document.getElementById('bCat');
  sel.innerHTML=cats.map(c=>`<option value="${c.id}">${c.icon} ${c.name}</option>`).join('');
  document.getElementById('bMonth').value=m;
  const bl=document.getElementById('budgetList');
  if(!data.length){bl.innerHTML='<div class="card empty">No budgets set for this month. Click "Set Budget" to start.</div>';return}
  bl.innerHTML=data.map(b=>{
    const pct=b.amount>0?Math.min(b.spent/b.amount*100,100):0;
    const over=b.spent>b.amount;
    const fill=over?'var(--red)':pct>70?'var(--yellow)':'var(--green)';
    return`<div class="card" style="margin-bottom:1rem">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.75rem">
        <div style="display:flex;align-items:center;gap:.75rem"><span style="font-size:1.5rem">${b.category_icon}</span><div><strong>${b.category_name}</strong><div style="font-size:.8rem;color:var(--muted)">${m}</div></div></div>
        <div style="text-align:right"><div style="font-weight:700;color:${over?'var(--red)':'var(--text)'}">${fmt(b.spent)} <span style="color:var(--muted);font-size:.8rem">/ ${fmt(b.amount)}</span></div>${over?'<div style="font-size:.75rem;color:var(--red)">⚠️ Over budget!</div>':''}</div>
      </div>
      <div class="progress-bar-bg"><div class="progress-bar-fill" style="width:${pct}%;background:${fill}"></div></div>
    </div>`;
  }).join('');
}

async function submitBudget(){
  const body={category_id:document.getElementById('bCat').value,month:document.getElementById('bMonth').value,amount:document.getElementById('bAmount').value};
  if(!body.amount){toast('Enter amount','error');return}
  await fetch('/api/budgets',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  toast('Budget saved ✅');closeModal('budgetModal');loadBudgets();
}

// ── ANALYTICS ──
async function loadTrend(){
  const y=getYear();
  const data=await fetch(`/api/trend?year=${y}`).then(r=>r.json());
  const labels=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  if(trendChart)trendChart.destroy();
  trendChart=new Chart(document.getElementById('trendChart'),{
    type:'line',
    data:{
      labels,
      datasets:[
        {label:'Income',data:data.map(d=>d.income),borderColor:'#22c55e',backgroundColor:'#22c55e20',fill:true,tension:.3},
        {label:'Expense',data:data.map(d=>d.expense),borderColor:'#ef4444',backgroundColor:'#ef444420',fill:true,tension:.3},
      ]
    },
    options:{plugins:{legend:{labels:{color:'#e8e8f0'}}},scales:{x:{ticks:{color:'#6b6b80'}},y:{ticks:{color:'#6b6b80',callback:v=>'₹'+v.toLocaleString()}}}}
  });
}

// ── CATEGORIES ──
async function loadCategories(){
  const data=await fetch('/api/categories').then(r=>r.json());
  const grid=document.getElementById('catGrid');
  grid.innerHTML=data.map(c=>`
    <div class="card" style="border-left:4px solid ${c.color};display:flex;align-items:center;gap:1rem;padding:1rem">
      <span style="font-size:2rem">${c.icon}</span>
      <div><strong>${c.name}</strong><div style="font-size:.8rem;color:var(--muted)">${c.color}</div></div>
    </div>`).join('');
}

async function submitCategory(){
  const body={name:document.getElementById('cName').value,icon:document.getElementById('cIcon').value||'💰',color:document.getElementById('cColor').value};
  if(!body.name){toast('Enter name','error');return}
  const r=await fetch('/api/categories',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const d=await r.json();
  if(d.success){toast('Category added ✅');closeModal('catModal');loadCategories()}
  else toast(d.message,'error');
}

// ── INIT ──
document.getElementById('eDate').value=new Date().toISOString().slice(0,10);
document.getElementById('iDate').value=new Date().toISOString().slice(0,10);
loadDashboard();
</script>
</body>
</html>
"""

# ─────────────────────────── API ROUTES ───────────────────────────

@app.route("/")
def index():
    return render_template_string(HTML,
        current_month=datetime.today().strftime("%Y-%m"),
        current_year=datetime.today().strftime("%Y")
    )

@app.route("/api/categories", methods=["GET"])
def api_get_categories():
    return jsonify(db.get_all_categories())

@app.route("/api/categories", methods=["POST"])
def api_add_category():
    data = request.json
    ok, msg = db.add_category(data.get("name"), data.get("icon","💰"), data.get("color","#6366f1"))
    return jsonify({"success": ok, "message": msg})

@app.route("/api/expenses", methods=["GET"])
def api_get_expenses():
    month = request.args.get("month")
    return jsonify(db.get_expenses(month=month))

@app.route("/api/expenses", methods=["POST"])
def api_add_expense():
    d = request.json
    try:
        db.add_expense(d["title"], float(d["amount"]), int(d["category_id"]),
                       d["date"], d.get("note",""), d.get("payment_mode","Cash"))
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route("/api/expenses/<int:eid>", methods=["DELETE"])
def api_del_expense(eid):
    db.delete_expense(eid)
    return jsonify({"success": True})

@app.route("/api/income", methods=["GET"])
def api_get_income():
    month = request.args.get("month")
    return jsonify(db.get_income(month=month))

@app.route("/api/income", methods=["POST"])
def api_add_income():
    d = request.json
    db.add_income(d["title"], float(d["amount"]), d["date"],
                  d.get("source","Salary"), d.get("note",""))
    return jsonify({"success": True})

@app.route("/api/income/<int:iid>", methods=["DELETE"])
def api_del_income(iid):
    db.delete_income(iid)
    return jsonify({"success": True})

@app.route("/api/budgets", methods=["GET"])
def api_get_budgets():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    return jsonify(db.get_budgets(month))

@app.route("/api/budgets", methods=["POST"])
def api_set_budget():
    d = request.json
    db.set_budget(int(d["category_id"]), d["month"], float(d["amount"]))
    return jsonify({"success": True})

@app.route("/api/summary")
def api_summary():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    return jsonify(db.get_monthly_summary(month))

@app.route("/api/breakdown")
def api_breakdown():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    return jsonify(db.get_category_breakdown(month))

@app.route("/api/daily")
def api_daily():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    return jsonify(db.get_daily_spending(month))

@app.route("/api/top")
def api_top():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    return jsonify(db.get_top_expenses(month))

@app.route("/api/trend")
def api_trend():
    year = request.args.get("year", datetime.today().strftime("%Y"))
    return jsonify(db.get_monthly_trend(year))

if __name__ == "__main__":
    print("\n🚀 Smart Expense Tracker Web App")
    print("   http://localhost:5000\n")
    app.run(debug=True, port=5000)
