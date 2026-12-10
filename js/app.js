/* Browser preview router and pages. Every page renders demo data via VCApi.
   Print/PDF export uses window.print() with print CSS (no ReportLab). */
(function () {
  const app = document.getElementById("app");
  const nav = document.getElementById("main-nav");
  const bottomNav = document.getElementById("bottom-nav");
  const userBox = document.getElementById("user-box");

  // Current preview role. Switch with the selector in the top bar.
  let role = "customer";

  const menus = {
    super_admin: [
      ["#/admin", "Dashboard"], ["#/admin/users", "Users"], ["#/admin/videos", "Videos"],
      ["#/admin/payments", "Payments"], ["#/admin/tools", "AI Tools"], ["#/admin/tickets", "Support"],
      ["#/admin/reports", "Reports"]
    ],
    customer: [
      ["#/customer", "Dashboard"], ["#/create", "Create"], ["#/customer/videos", "My videos"],
      ["#/pricing", "Pricing"], ["#/customer/billing", "Billing"]
    ],
    staff: [["#/staff", "Support"], ["#/admin/tickets", "Tickets"]]
  };

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const badge = (text, cls) => `<span class="badge ${cls || ""}">${esc(text)}</span>`;
  const statusBadge = (s) => badge(s, s === "ready" || s === "paid" ? "ok" : s === "failed" || s === "refunded" ? "danger" : "warn");
  const initials = (name) => esc(String(name || "?").slice(0, 2).toUpperCase());

  function renderNav() {
    const current = location.hash || "#/";
    nav.innerHTML = (menus[role] || []).map(([href, label]) =>
      `<a href="${href}" class="${current === href ? "active" : ""}">${label}</a>`).join("");
    bottomNav.innerHTML = (menus[role] || []).slice(0, 5).map(([href, label]) =>
      `<a href="${href}" class="${current === href ? "active" : ""}">${label}</a>`).join("");
    userBox.innerHTML = `<span class="avatar">${initials(role)}</span>` +
      `<span>Signed in as <strong>${esc(role.replace("_", " "))}</strong></span>` +
      `<select id="role-switch" class="input" style="width:auto;margin:0;padding:6px 10px">` +
      ["customer", "super_admin", "staff"].map((r) => `<option value="${r}" ${r === role ? "selected" : ""}>${r}</option>`).join("") + `</select>`;
    document.getElementById("role-switch").onchange = (e) => {
      role = e.target.value;
      location.hash = role === "super_admin" ? "#/admin" : role === "staff" ? "#/staff" : "#/customer";
    };
  }

  const pageHeader = (title, actions) =>
    `<div class="page-title"><h1>${esc(title)}</h1><div class="actions no-print">${actions || ""}</div></div>`;

  const hero = (title, text, actions) => `
    <section class="hero">
      <h1>${esc(title)}</h1>
      <p>${esc(text)}</p>
      <div class="actions no-print">${actions || ""}</div>
    </section>`;

  const printButton = `<button class="btn secondary" onclick="window.print()">Export PDF (print)</button>`;

  const skeleton = `<div class="grid"><div class="card skeleton"></div><div class="card skeleton"></div><div class="card skeleton"></div></div>`;

  // ---------- Pages ----------
  async function adminDashboard() {
    const [users, videos, payments] = await Promise.all([VCApi.listUsers(), VCApi.listVideos(), VCApi.listPayments()]);
    const revenue = payments.filter((p) => p.status === "paid").reduce((s, p) => s + p.amount, 0);
    return hero("Super Admin dashboard", "Monitor users, videos, revenue and AI usage across VideoCraft AI.",
      printButton) + `
      <div class="grid">
        <div class="card stat"><div class="label">Total users</div><div class="value">${users.length}</div></div>
        <div class="card stat"><div class="label">Suspended</div><div class="value">${users.filter((u) => u.is_suspended).length}</div></div>
        <div class="card stat"><div class="label">Videos</div><div class="value">${videos.length}</div></div>
        <div class="card stat"><div class="label">Revenue</div><div class="value">$${revenue}</div></div>
      </div>
      <div class="card"><h3>Recent videos</h3>${videoGallery(videos)}</div>`;
  }

  async function adminUsers() {
    const users = await VCApi.listUsers();
    return pageHeader("Users", printButton) + `<div class="card table-wrap"><table>
      <tr><th>User</th><th>Email</th><th>Role</th><th>Credits</th><th>Status</th></tr>
      ${users.map((u) => `<tr><td>${esc(u.username)}</td><td>${esc(u.email)}</td><td>${esc(u.role)}</td><td>${u.credits}</td><td>${u.is_suspended ? badge("suspended", "danger") : badge("active", "ok")}</td></tr>`).join("")}
    </table></div>`;
  }

  async function adminVideos() {
    return pageHeader("Videos", printButton) + `<div class="card">${videoGallery(await VCApi.listVideos())}</div>`;
  }

  async function adminPayments() {
    const payments = await VCApi.listPayments();
    return pageHeader("Payments", printButton) + `<div class="card table-wrap"><table>
      <tr><th>Invoice</th><th>User</th><th>Amount</th><th>Status</th><th>Date</th></tr>
      ${payments.map((p) => `<tr><td>${esc(p.invoice)}</td><td>${esc(p.user)}</td><td>$${p.amount}</td><td>${statusBadge(p.status)}</td><td>${esc(p.date)}</td></tr>`).join("")}
    </table></div>`;
  }

  async function adminTools() {
    const tools = await VCApi.listTools();
    return pageHeader("AI tools") + `<div class="card table-wrap"><table>
      <tr><th>Tool</th><th>Credit cost</th><th>Enabled</th></tr>
      ${tools.map((t) => `<tr><td>${esc(t.name)}</td><td>${t.credit_cost}</td><td>${t.enabled ? badge("on", "ok") : badge("off", "danger")}</td></tr>`).join("")}
    </table></div>`;
  }

  async function adminTickets() {
    const tickets = await VCApi.listTickets();
    return pageHeader("Support tickets") + `<div class="card table-wrap"><table>
      <tr><th>#</th><th>Subject</th><th>User</th><th>Status</th></tr>
      ${tickets.map((t) => `<tr><td>${t.id}</td><td>${esc(t.subject)}</td><td>${esc(t.user)}</td><td>${badge(t.status)}</td></tr>`).join("")}
    </table></div>`;
  }

  async function adminReports() {
    const [users, videos, payments] = await Promise.all([VCApi.listUsers(), VCApi.listVideos(), VCApi.listPayments()]);
    const revenue = payments.filter((p) => p.status === "paid").reduce((s, p) => s + p.amount, 0);
    return pageHeader("Reports", printButton) + `
      <div class="card"><h3>Summary</h3>
        <p>Users: ${users.length} &middot; Videos: ${videos.length} &middot; Paid revenue: $${revenue}</p>
        <p class="muted report-only">Generated from VideoCraft AI preview data. Printed on ${new Date().toLocaleDateString()}.</p>
      </div>
      <div class="card"><h3>Payments</h3>${adminPaymentsRows(payments)}</div>`;
  }

  function adminPaymentsRows(payments) {
    return `<div class="table-wrap"><table><tr><th>Invoice</th><th>User</th><th>Amount</th><th>Status</th></tr>${payments.map((p) =>
      `<tr><td>${esc(p.invoice)}</td><td>${esc(p.user)}</td><td>$${p.amount}</td><td>${statusBadge(p.status)}</td></tr>`).join("")}</table></div>`;
  }

  async function customerDashboard() {
    const me = await VCApi.me();
    const videos = (await VCApi.listVideos()).filter((v) => v.owner === me.username);
    return hero("Welcome back, " + me.username, "Describe an idea and turn it into a cinematic AI video in seconds.",
      `<a class="btn" href="#/create">Create a new video</a>`) + `
      <div class="grid">
        <div class="card stat"><div class="label">Available credits</div><div class="value">${me.credits}</div></div>
        <div class="card stat"><div class="label">Videos generated</div><div class="value">${videos.length}</div></div>
        <div class="card stat"><div class="label">Scripts created</div><div class="value">0</div></div>
        <div class="card stat"><div class="label">Captions generated</div><div class="value">0</div></div>
      </div>
      <div class="card" style="margin-top:20px"><h3>Recent video gallery</h3>${videoGallery(videos)}</div>
      <div class="actions"><a class="btn secondary" href="#/customer/videos">Open my library</a></div>`;
  }

  async function customerVideos() {
    const me = await VCApi.me();
    const videos = (await VCApi.listVideos()).filter((v) => v.owner === me.username);
    return pageHeader("My videos", printButton) + `<div class="card">${videoGallery(videos)}</div>`;
  }

  async function createPage() {
    return pageHeader("Create an AI video") + `
      <form class="card" id="create-form">
        <div class="form-row">
          <div><label>AI tool</label>
            <select name="tool">
              <option value="text_to_video">Text to Video (20 credits)</option>
              <option value="image_to_video">Image to Video (15 credits)</option>
              <option value="script_to_video">Script to Video (30 credits)</option>
              <option value="voiceover">AI Voiceover (5 credits)</option>
              <option value="captions">Auto Captions (3 credits)</option>
            </select></div>
          <div><label>Title</label><input class="input" name="title" required maxlength="150"></div>
        </div>
        <label>Prompt</label><textarea class="input" name="prompt" rows="4" required minlength="10" placeholder="Describe your video…"></textarea>
        <div class="actions"><button class="btn" type="submit">Generate video</button></div>
        <p class="muted">Demo mode: videos are simulated and no AI service is called.</p>
        <div id="create-msg"></div>
      </form>`;
  }

  async function pricingPage() {
    const plans = await VCApi.listPlans();
    return hero("Simple pricing", "Choose the plan that fits your creative workflow.") +
      `<div class="grid">${plans.map((p) => `
      <div class="card plan-card ${p.popular ? "popular" : ""}">
        <h3>${esc(p.name)} ${p.popular ? badge("popular", "ok") : ""}</h3>
        <div class="price">$${p.monthly_price}<span class="muted">/mo</span></div>
        <ul>${p.features.map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
        <div class="actions"><button class="btn" type="button">Upgrade</button></div>
      </div>`).join("")}</div>`;
  }

  async function billingPage() {
    const me = await VCApi.me();
    const payments = (await VCApi.listPayments()).filter((p) => p.user === me.username);
    return pageHeader("Billing", printButton) + `<div class="card"><p>Available credits: <strong>${me.credits}</strong></p>${adminPaymentsRows(payments)}</div>`;
  }

  async function staffDashboard() {
    const tickets = await VCApi.listTickets();
    return hero("Support dashboard", "Review and resolve customer tickets.") + `<div class="card table-wrap"><table>
      <tr><th>#</th><th>Subject</th><th>User</th><th>Status</th></tr>
      ${tickets.map((t) => `<tr><td>${t.id}</td><td>${esc(t.subject)}</td><td>${esc(t.user)}</td><td>${badge(t.status)}</td></tr>`).join("")}
    </table></div>`;
  }

  // Gallery cards with thumbnail, play button and duration label.
  function videoGallery(videos) {
    if (!videos.length) return `<p class="muted">No videos yet.</p>`;
    return `<div class="video-grid">${videos.map((v) => `
      <div class="card">
        <div class="video-thumb"><span class="play-btn" aria-hidden="true">▶</span><span class="duration">0:15</span></div>
        <h3>${esc(v.title)}</h3>
        <p class="muted">${esc(v.tool)} · ${v.credits_used} credits</p>
        <div class="actions">${statusBadge(v.status)} <span class="muted">${esc(v.owner)}</span></div>
      </div>`).join("")}</div>`;
  }

  // ---------- Router ----------
  const routes = [
    [/^#\/?$/, () => { role = "customer"; return customerDashboard(); }],
    [/^#\/admin$/, () => { role = "super_admin"; return adminDashboard(); }],
    [/^#\/admin\/users$/, adminUsers],
    [/^#\/admin\/videos$/, adminVideos],
    [/^#\/admin\/payments$/, adminPayments],
    [/^#\/admin\/tools$/, adminTools],
    [/^#\/admin\/tickets$/, adminTickets],
    [/^#\/admin\/reports$/, adminReports],
    [/^#\/customer$/, () => { role = "customer"; return customerDashboard(); }],
    [/^#\/customer\/videos$/, customerVideos],
    [/^#\/customer\/billing$/, billingPage],
    [/^#\/create$/, () => { role = "customer"; return createPage(); }],
    [/^#\/pricing$/, pricingPage],
    [/^#\/staff$/, () => { role = "staff"; return staffDashboard(); }]
  ];

  async function render() {
    const hash = location.hash || "#/";
    const route = routes.find(([re]) => re.test(hash)) || routes[0];
    renderNav();
    app.innerHTML = skeleton;
    try {
      app.innerHTML = await route[1]();
      bindCreateForm();
    } catch (err) {
      app.innerHTML = `<div class="flash error">${esc(err.message)}</div>`;
    }
    renderNav();
  }

  function bindCreateForm() {
    const form = document.getElementById("create-form");
    if (!form) return;
    form.onsubmit = async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form).entries());
      const msg = document.getElementById("create-msg");
      try {
        const res = await VCApi.createVideo(data);
        msg.innerHTML = `<div class="flash">Video "${esc(res.video.title)}" is ready. Credits left: ${res.credits}.</div>`;
      } catch (err) {
        msg.innerHTML = `<div class="flash error">${esc(err.message)}</div>`;
      }
    };
  }

  window.addEventListener("hashchange", render);
  if (!location.hash) location.hash = "#/";
  render();
})();