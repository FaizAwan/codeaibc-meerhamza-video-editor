/* API service layer.
   - Browser preview (window.VC_MODE === "demo"): answers from local demo data. No server.
   - Deployed (window.VC_MODE === "api"): calls the Django REST API under /api/.
   Pages never talk to fetch() directly; they call VCApi only. */
(function () {
  const MODE = window.VC_MODE || "demo";
  const API_BASE = window.VC_API_BASE || "/api";

  const demo = {
    users: [
      { id: 1, username: "admin", email: "admin@videocraft.ai", role: "super_admin", credits: 0, is_suspended: false, video_count: 0 },
      { id: 2, username: "ava", email: "ava@acme.com", role: "customer", credits: 320, is_suspended: false, video_count: 12 },
      { id: 3, username: "liam", email: "liam@studio.io", role: "customer", credits: 40, is_suspended: false, video_count: 5 },
      { id: 4, username: "sofia", email: "sofia@support.ai", role: "staff", credits: 0, is_suspended: false, video_count: 0 },
      { id: 5, username: "noah", email: "noah@example.com", role: "customer", credits: 0, is_suspended: true, video_count: 1 }
    ],
    videos: [
      { id: 101, title: "Product launch teaser", tool: "Text to Video", status: "ready", credits_used: 20, owner: "ava", is_demo: true },
      { id: 102, title: "Spring sale ad", tool: "Image to Video", status: "ready", credits_used: 15, owner: "liam", is_demo: true },
      { id: 103, title: "Onboarding explainer", tool: "Script to Video", status: "processing", credits_used: 30, owner: "ava", is_demo: true },
      { id: 104, title: "Podcast intro voice", tool: "AI Voiceover", status: "failed", credits_used: 5, owner: "noah", is_demo: true }
    ],
    payments: [
      { invoice: "INV-1001", user: "ava", amount: 49, status: "paid", date: "2025-05-01" },
      { invoice: "INV-1002", user: "liam", amount: 19, status: "paid", date: "2025-05-03" },
      { invoice: "INV-1003", user: "noah", amount: 19, status: "refunded", date: "2025-05-06" }
    ],
    tools: [
      { key: "text_to_video", name: "Text to Video", enabled: true, credit_cost: 20 },
      { key: "image_to_video", name: "Image to Video", enabled: true, credit_cost: 15 },
      { key: "script_to_video", name: "Script to Video", enabled: true, credit_cost: 30 },
      { key: "voiceover", name: "AI Voiceover", enabled: true, credit_cost: 5 },
      { key: "captions", name: "Auto Captions", enabled: true, credit_cost: 3 }
    ],
    tickets: [
      { id: 1, subject: "Video stuck in processing", user: "ava", status: "open" },
      { id: 2, subject: "Refund request", user: "liam", status: "in_progress" }
    ],
    plans: [
      { name: "Starter", monthly_price: 19, monthly_credits: 200, max_video_seconds: 30, max_resolution: "720p", features: ["200 credits / month", "720p export", "Auto captions"] },
      { name: "Pro", monthly_price: 49, monthly_credits: 800, max_video_seconds: 90, max_resolution: "1080p", features: ["800 credits / month", "1080p export", "No watermark"], popular: true },
      { name: "Studio", monthly_price: 129, monthly_credits: 3000, max_video_seconds: 120, max_resolution: "4K", features: ["3000 credits / month", "4K export", "Priority queue"] }
    ],
    me: { id: 2, username: "ava", role: "customer", credits: 320 }
  };

  async function request(path, options) {
    const res = await fetch(API_BASE + path, Object.assign({ credentials: "same-origin", headers: { "Content-Type": "application/json" } }, options || {}));
    if (!res.ok) throw new Error("Request failed: " + res.status);
    return res.json();
  }

  const demoDelay = (value) => new Promise((resolve) => setTimeout(() => resolve(JSON.parse(JSON.stringify(value))), 120));

  window.VCApi = {
    mode: MODE,
    me() { return MODE === "demo" ? demoDelay(demo.me) : request("/me/"); },
    listUsers() { return MODE === "demo" ? demoDelay(demo.users) : request("/admin/users/"); },
    listVideos() { return MODE === "demo" ? demoDelay(demo.videos) : request("/videos/"); },
    listPayments() { return MODE === "demo" ? demoDelay(demo.payments) : request("/admin/payments/"); },
    listTools() { return MODE === "demo" ? demoDelay(demo.tools) : request("/admin/tools/"); },
    listTickets() { return MODE === "demo" ? demoDelay(demo.tickets) : request("/admin/tickets/"); },
    listPlans() { return MODE === "demo" ? demoDelay(demo.plans) : request("/plans/"); },
    createVideo(payload) {
      if (MODE === "demo") {
        const cost = { text_to_video: 20, image_to_video: 15, script_to_video: 30, voiceover: 5, captions: 3 }[payload.tool] || 10;
        if (demo.me.credits < cost) return Promise.reject(new Error("Not enough credits."));
        demo.me.credits -= cost;
        const video = { id: Date.now(), title: payload.title, tool: payload.tool, status: "ready", credits_used: cost, owner: demo.me.username, is_demo: true };
        demo.videos.unshift(video);
        return demoDelay({ ok: true, video, credits: demo.me.credits });
      }
      return request("/videos/", { method: "POST", body: JSON.stringify(payload) });
    }
  };
})();