"use strict";

const TICKETS = [
  { id: "SW-48291", name: "Meera Sharma", initials: "MS", color: "#f1e9dc", issue: "Missing item", message: "My paneer tikka was missing from the order. I received everything else, but that was the main dish I ordered. Could you please help?", order: "₹849", orderValue: 849, delay: 0, claims: 1, evidence: true, updated: "2 min ago", status: "Open", assignee: "AK", time: "2 min ago", kind: "missing" },
  { id: "SW-48287", name: "Rahul Verma", initials: "RV", color: "#e7edf5", issue: "Late delivery", message: "Order arrived 48 minutes late and the food was cold by then. I had already contacted support once this month about a similar delay.", order: "₹1,240", orderValue: 1240, delay: 48, claims: 2, evidence: false, updated: "8 min ago", status: "Open", assignee: "PS", time: "8 min ago", kind: "late" },
  { id: "SW-48275", name: "Ananya Iyer", initials: "AI", color: "#eee6f3", issue: "Order not received", message: "The app says delivered but nothing was handed to me. I checked with the reception desk and my neighbours too.", order: "₹1,890", orderValue: 1890, delay: 72, claims: 0, evidence: true, updated: "14 min ago", status: "Open", assignee: "AK", time: "14 min ago", kind: "undelivered" },
  { id: "SW-48268", name: "Kabir Khan", initials: "KK", color: "#e6f0ed", issue: "Wrong item", message: "I ordered a veg thali but received a chicken meal instead. I'm vegetarian and can't eat this. Please advise urgently.", order: "₹525", orderValue: 525, delay: 0, claims: 0, evidence: true, updated: "21 min ago", status: "Open", assignee: "RM", time: "21 min ago", kind: "wrong" },
  { id: "SW-48252", name: "Priya Menon", initials: "PM", color: "#f4e8e4", issue: "Refund status", message: "My order was cancelled yesterday, but I still don't see the refund in my bank. Can you tell me how long it usually takes?", order: "₹680", orderValue: 680, delay: 0, claims: 0, evidence: false, updated: "36 min ago", status: "Open", assignee: "PS", time: "36 min ago", kind: "refund" },
  { id: "SW-48240", name: "Dev Patel", initials: "DP", color: "#e9e9f2", issue: "Food quality", message: "The biryani was leaking from the packaging and quite cold. The container was open when it arrived.", order: "₹1,560", orderValue: 1560, delay: 31, claims: 3, evidence: false, updated: "52 min ago", status: "Open", assignee: "RM", time: "52 min ago", kind: "quality" },
  { id: "SW-48231", name: "Sana Khan", initials: "SK", color: "#f3eee1", issue: "Cancellation", message: "I placed this by mistake and cancelled within a minute. The restaurant had not started preparing it yet.", order: "₹430", orderValue: 430, delay: 0, claims: 0, evidence: false, updated: "1 hr ago", status: "Open", assignee: "AK", time: "1 hr ago", kind: "cancel" },
  { id: "SW-48213", name: "Ishaan Rao", initials: "IR", color: "#e5efeb", issue: "Missing item", message: "The complimentary dessert wasn't in the bag. The rest of the order was correct.", order: "₹390", orderValue: 390, delay: 0, claims: 0, evidence: false, updated: "2 hr ago", status: "Resolved", assignee: "PS", time: "2 hr ago", kind: "missing" }
];

const POLICIES = [
  { id: "delivery", title: "Delivery delay review", category: "Delivery", description: "When to review a reported late or undelivered order.", terms: ["late", "delay", "delayed", "cold", "time", "minutes", "delivered", "not received", "missing delivery", "where is", "order status"], answer: "For a reported late or undelivered order, first verify the live order timeline and delivery status. If the order is marked delivered but the customer has not received it, confirm the handoff details and escalate for a delivery investigation. For a late order, check the estimated arrival time against the actual timeline before discussing a resolution." },
  { id: "items", title: "Missing or incorrect items", category: "Order issue", description: "How to review a missing item or incorrect dish claim.", terms: ["missing", "item", "wrong", "incorrect", "dish", "food", "vegetarian", "veg", "non veg", "received", "paneer", "chicken"], answer: "For a missing or incorrect item, confirm the item against the order receipt and ask which item was affected. Record any customer-provided photo or other evidence if available; do not make evidence a requirement for listening to the report. Assess the affected item under the current support workflow and explain the reviewed next step to the customer." },
  { id: "refunds", title: "Refund status and timing", category: "Payments", description: "What to check when a customer asks about their refund.", terms: ["refund", "refunded", "bank", "payment", "money", "credited", "credit", "status", "cancelled", "canceled", "transaction", "wallet"], answer: "For a refund-status question, verify that the refund was initiated and check its transaction reference and payment method. Refund posting time can vary by payment provider and bank, so do not promise a fixed arrival date unless the live transaction details support it. If the expected period has passed, escalate with the transaction reference." },
  { id: "cancellations", title: "Order cancellation review", category: "Orders", description: "Steps for reviewing a cancellation request.", terms: ["cancel", "cancellation", "cancelled", "canceled", "mistake", "placed", "preparing", "restaurant"], answer: "For a cancellation request, check when it was placed and cancelled, and whether preparation or dispatch had started. Review the applicable order and payment details before explaining eligibility or the next step. Do not promise a refund or fee waiver without confirming the current case details." }
];

const state = { activeFilter: "all", query: "", selectedId: null, tickets: TICKETS.map((ticket) => ({ ...ticket })) };
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const safeText = (value) => String(value).replace(/[&<>"']/g, (character) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[character]);

function assessRisk(ticket) {
  let score = 12;
  const factors = [];
  if (ticket.orderValue >= 1500) { score += 28; factors.push({ label: "High order value +28", positive: false }); }
  else if (ticket.orderValue >= 700) { score += 18; factors.push({ label: "Order value +18", positive: false }); }
  else { score += 8; factors.push({ label: "Lower order value +8", positive: false }); }

  if (ticket.kind === "missing" || ticket.kind === "wrong" || ticket.kind === "undelivered") {
    score += 18;
    factors.push({ label: "Item / delivery claim +18", positive: false });
  }
  if (ticket.delay >= 60) { score += 20; factors.push({ label: "Long delay +20", positive: false }); }
  else if (ticket.delay >= 30) { score += 12; factors.push({ label: "Delivery delay +12", positive: false }); }
  else if (ticket.delay > 0) { score += 4; factors.push({ label: "Short delay +4", positive: false }); }
  if (ticket.claims >= 3) { score += 20; factors.push({ label: "Prior claims +20", positive: false }); }
  else if (ticket.claims > 0) { score += 8; factors.push({ label: "Prior claims +8", positive: false }); }
  if (ticket.evidence) { score -= 8; factors.push({ label: "Evidence provided −8", positive: true }); }

  score = Math.max(0, Math.min(100, score));
  const level = score >= 65 ? "high" : score >= 35 ? "medium" : "low";
  return { score, level, factors, recommendation: level === "high" ? "Review the order timeline and claim details with care." : level === "medium" ? "Check the reported issue against order details before deciding." : "Follow the standard case review and confirm the customer's issue." };
}

function triage(ticket) {
  const text = `${ticket.issue} ${ticket.message}`.toLowerCase();
  let category = ticket.issue;
  if (/not received|never arrived|not delivered|marked delivered/.test(text)) category = "Order not received";
  else if (/missing|not in the bag/.test(text)) category = "Missing item";
  else if (/wrong|incorrect|instead|vegetarian/.test(text)) category = "Wrong item";
  else if (/refund|bank|credited|payment/.test(text)) category = "Refund status";
  else if (/cancel/.test(text)) category = "Cancellation";
  else if (/late|delay|minutes/.test(text)) category = "Late delivery";
  else if (/cold|quality|leaking|packaging|open/.test(text)) category = "Food quality";

  const urgent = /vegetarian|allerg|unsafe|not received|never arrived|not delivered|marked delivered/.test(text);
  const priority = urgent ? "Urgent" : ticket.orderValue >= 1200 || ticket.claims >= 2 ? "High" : "Normal";
  const team = category === "Refund status" ? "Payments" : category === "Cancellation" ? "Order support" : category === "Late delivery" || category === "Order not received" ? "Delivery care" : "Order support";
  const slaMinutes = urgent ? 5 : priority === "High" ? 15 : 30;
  return { category, priority, team, slaMinutes };
}

function ticketAvatar(ticket) {
  return `<span class="avatar avatar-customer" style="background:${safeText(ticket.color)}">${safeText(ticket.initials)}</span>`;
}

function riskBadge(ticket) {
  const risk = assessRisk(ticket);
  return `<span class="risk-badge risk-${risk.level}"><span>●</span>${risk.level[0].toUpperCase() + risk.level.slice(1)} · ${risk.score}</span>`;
}

function priorityBadge(ticket) {
  const { priority } = triage(ticket);
  return `<span class="priority-badge priority-${priority.toLowerCase()}">${priority === "Urgent" ? "!" : "●"} ${priority}</span>`;
}

function ticketRow(ticket, inbox = false) {
  const { category } = triage(ticket);
  const status = ticket.status === "Resolved" ? "Resolved" : "Open";
  return `<tr class="ticket-row" tabindex="0" role="button" aria-label="Open ${safeText(ticket.id)}, ${safeText(ticket.name)}" data-ticket-id="${safeText(ticket.id)}">
    <td><div class="customer-cell">${ticketAvatar(ticket)}<span class="customer-copy"><strong>${safeText(ticket.name)}</strong><small>${safeText(ticket.id)}</small></span></div></td>
    <td><span class="issue-label"><span class="issue-emoji">${category === "Missing item" || category === "Wrong item" ? "◈" : category === "Late delivery" || category === "Order not received" ? "◷" : category === "Refund status" ? "↗" : category === "Food quality" ? "✳" : "↺"}</span>${safeText(category)}</span></td>
    <td>${safeText(ticket.order)}</td><td>${riskBadge(ticket)}</td><td>${priorityBadge(ticket)}</td>
    ${inbox ? `<td><span class="assignee-cell"><span class="assignee-avatar">${safeText(ticket.assignee)}</span>${ticket.assignee === "AK" ? "You" : ticket.assignee === "PS" ? "Priya S." : "Rohan M."}</span></td><td><span class="status-badge status-${status.toLowerCase()}">${status}</span></td>` : `<td>${safeText(ticket.updated)}</td><td><span class="row-arrow">›</span></td>`}
  </tr>`;
}

function getVisibleTickets() {
  const query = state.query.trim().toLowerCase();
  return state.tickets.filter((ticket) => {
    const risk = assessRisk(ticket);
    const { priority } = triage(ticket);
    const matchesFilter = state.activeFilter === "all" ||
      (state.activeFilter === "open" && ticket.status === "Open") ||
      (state.activeFilter === "high" && risk.level === "high") ||
      (state.activeFilter === "urgent" && priority === "Urgent") ||
      (state.activeFilter === "resolved" && ticket.status === "Resolved");
    const matchesQuery = !query || `${ticket.name} ${ticket.id} ${ticket.issue} ${ticket.message}`.toLowerCase().includes(query);
    return matchesFilter && matchesQuery;
  });
}

function renderTickets() {
  const openTickets = state.tickets.filter((ticket) => ticket.status === "Open");
  const visible = getVisibleTickets();
  $("#overview-ticket-rows").innerHTML = openTickets.slice(0, 5).map((ticket) => ticketRow(ticket)).join("");
  $("#inbox-ticket-rows").innerHTML = visible.map((ticket) => ticketRow(ticket, true)).join("");
  $("#open-count").textContent = String(openTickets.length);
  $("#metric-open").textContent = String(openTickets.length);
  $("#metric-risk").textContent = String(openTickets.filter((ticket) => assessRisk(ticket).level === "high").length);
  $("#metric-resolved").textContent = String(state.tickets.filter((ticket) => ticket.status === "Resolved").length);
  $("#attention-count").textContent = String(openTickets.length);
  $("#filter-all-count").textContent = String(state.tickets.length);
  $("#ticket-total").textContent = `Showing ${visible.length} of ${state.tickets.length} tickets`;
  $("#empty-state").hidden = visible.length > 0;
  $("#inbox-ticket-rows").closest("table").hidden = visible.length === 0;
  renderQueueSnapshot();
  renderRiskCards();
  $$("[data-ticket-id]").forEach((row) => {
    row.addEventListener("click", () => openTicket(row.dataset.ticketId));
    row.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        openTicket(row.dataset.ticketId);
      }
    });
  });
}

function renderQueueSnapshot() {
  const categories = new Map();
  state.tickets.filter((ticket) => ticket.status === "Open").forEach((ticket) => {
    const category = triage(ticket).category;
    categories.set(category, (categories.get(category) || 0) + 1);
  });
  const sorted = Array.from(categories.entries()).sort((a, b) => b[1] - a[1]).slice(0, 4);
  const largest = Math.max(1, ...sorted.map(([, count]) => count));
  $("#queue-bars").innerHTML = sorted.map(([category, count]) => `<div class="queue-bar-row"><span>${safeText(category)}</span><div class="queue-track"><div class="queue-fill" style="width:${Math.round(count / largest * 100)}%"></div></div><strong>${count}</strong></div>`).join("");
}

function renderRiskCards() {
  $("#risk-review-grid").innerHTML = state.tickets.filter((ticket) => ticket.status === "Open")
    .map((ticket) => ({ ticket, risk: assessRisk(ticket) }))
    .sort((a, b) => b.risk.score - a.risk.score)
    .map(({ ticket, risk }) => `<article class="risk-review-card">
      <div class="risk-card-top"><div class="risk-card-customer">${ticketAvatar(ticket)}<span><strong>${safeText(ticket.name)}</strong><small>${safeText(ticket.id)} · ${safeText(ticket.issue)}</small></span></div><div class="risk-score"><strong>${risk.score}</strong><span> / 100<br><b class="risk-badge risk-${risk.level}">${risk.level[0].toUpperCase() + risk.level.slice(1)} risk</b></span></div></div>
      <div class="risk-meter"><span class="meter-${risk.level}" style="width:${risk.score}%"></span></div>
      <p class="risk-factors-title">Signals in this score</p><div class="risk-factors">${risk.factors.map((factor) => `<span class="risk-factor ${factor.positive ? "positive" : ""}">${safeText(factor.label)}</span>`).join("")}</div>
      <div class="risk-review-note"><span>↗</span><span><strong>Human review:</strong> ${safeText(risk.recommendation)} This score is not a decision.</span></div>
    </article>`).join("");
}

function makeReply(ticket) {
  const { category } = triage(ticket);
  const opening = `Hi ${ticket.name.split(" ")[0]}, I'm sorry to hear about this.`;
  if (category === "Refund status") return `${opening} I understand you're checking on your cancelled order. I'll verify the refund status and payment reference first, as processing times can vary by payment method. If it's past the expected period, we'll help investigate.`;
  if (category === "Late delivery" || category === "Order not received") return `${opening} I'll check the delivery timeline and handoff details for order ${ticket.id} so we can review what happened. I'll share the next step as soon as I've verified the order.`;
  if (category === "Cancellation") return `${opening} I'll check the cancellation time and order preparation status for ${ticket.id} before confirming the available options.`;
  return `${opening} I've noted your report about ${category.toLowerCase()} on order ${ticket.id}. I'll compare it with your order details and review the appropriate next step. If you have a photo, you can share it to help us understand the issue.`;
}

function openTicket(id) {
  const ticket = state.tickets.find((item) => item.id === id);
  if (!ticket) return;
  state.selectedId = ticket.id;
  const drawer = $("#ticket-drawer");
  const risk = assessRisk(ticket);
  const { category, priority, team, slaMinutes } = triage(ticket);
  $("#drawer-ticket-id").textContent = ticket.id;
  $("#drawer-customer").textContent = ticket.name;
  $("#drawer-time").textContent = ticket.time;
  $("#drawer-message").textContent = ticket.message;
  $("#drawer-tags").innerHTML = `<span class="drawer-tag">${safeText(category)}</span><span class="drawer-tag">${safeText(priority)} priority</span><span class="drawer-tag">${safeText(ticket.status)}</span>`;
  $("#drawer-order").innerHTML = `<div><small>Order value</small><strong>${safeText(ticket.order)}</strong></div><div><small>Delivery delay</small><strong>${ticket.delay} min</strong></div><div><small>Prior claims</small><strong>${ticket.claims}</strong></div>`;
  $("#drawer-assessment").innerHTML = `<span class="assessment-icon">✳</span><span class="assessment-copy"><strong>${safeText(category)} · ${safeText(team)}</strong><p>${safeText(priority)} priority · Suggested first response within ${slaMinutes} minutes. Check the case details before responding.</p></span>`;
  $("#drawer-risk").innerHTML = `<span class="risk-badge risk-${risk.level}">${risk.score} / 100 · ${risk.level} risk</span>${risk.factors.map((factor) => `<span class="risk-factor ${factor.positive ? "positive" : ""}">${safeText(factor.label)}</span>`).join("")}`;
  $("#reply-draft").value = makeReply(ticket);
  $("#resolve-ticket").textContent = ticket.status === "Resolved" ? "Reopen ticket ↺" : "Mark resolved ✓";
  drawer.classList.add("open");
  drawer.setAttribute("aria-hidden", "false");
  drawer.inert = false;
  $("#drawer-backdrop").hidden = false;
  $("#close-drawer").focus();
}

function closeTicket() {
  const drawer = $("#ticket-drawer");
  drawer.classList.remove("open");
  drawer.setAttribute("aria-hidden", "true");
  drawer.inert = true;
  $("#drawer-backdrop").hidden = true;
  state.selectedId = null;
}

const normalize = (text) => text.toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, " ").split(/\s+/).filter((word) => word.length > 2);

function findPolicy(question) {
  const words = new Set(normalize(question));
  const scored = POLICIES.map((policy) => {
    const terms = new Set([...normalize(policy.title), ...normalize(policy.category), ...policy.terms.flatMap(normalize)]);
    let score = 0;
    words.forEach((word) => {
      if (terms.has(word)) score += 1;
    });
    if (question.toLowerCase().includes("refund") && policy.id === "refunds") score += 2;
    if (question.toLowerCase().includes("missing") && policy.id === "items") score += 2;
    if (question.toLowerCase().includes("late") && policy.id === "delivery") score += 2;
    if (question.toLowerCase().includes("cancel") && policy.id === "cancellations") score += 2;
    return { policy, score };
  }).sort((a, b) => b.score - a.score);
  return scored[0] && scored[0].score >= 1 ? scored[0].policy : null;
}

function addUserMessage(question) {
  const message = document.createElement("div");
  message.className = "chat-message user-message";
  message.innerHTML = `<div class="message-content"><div class="message-meta">YOU <span>·</span> JUST NOW</div><p>${safeText(question)}</p></div>`;
  $("#chat-thread").append(message);
}

function askPolicy(question) {
  const trimmed = question.trim();
  if (!trimmed) return;
  addUserMessage(trimmed);
  const policy = findPolicy(trimmed);
  const message = document.createElement("div");
  message.className = "chat-message assistant-message";
  const answer = policy
    ? `<div class="policy-answer"><p>${safeText(policy.answer)}</p><span class="policy-source-ref">▤ ${safeText(policy.title)} · Sample policy</span></div>`
    : `<div class="policy-answer policy-handoff"><p>I couldn't find a matching source in the sample policy library, so I can't give a policy-backed answer. Please check the current official guidance or ask a team lead before replying.</p><span class="policy-source-ref">No matching source · Human review recommended</span></div>`;
  message.innerHTML = `<div class="message-avatar">✳</div><div class="message-content"><div class="message-meta">CARE ASSISTANT <span>·</span> JUST NOW</div>${answer}${policy ? `<button class="draft-action" data-policy-draft="${safeText(policy.id)}">↗ Use this in a reply draft</button>` : ""}</div>`;
  $("#chat-thread").append(message);
  $("#chat-thread").scrollTop = $("#chat-thread").scrollHeight;
}

function renderPolicies() {
  $("#policy-source-list").innerHTML = POLICIES.map((policy) => `<div class="source-document"><span class="source-document-icon">▤</span><span><strong>${safeText(policy.title)}</strong><small>${safeText(policy.description)}</small></span></div>`).join("");
}

function showView(name) {
  const valid = ["overview", "inbox", "risk", "policy"].includes(name) ? name : "overview";
  $$(".view-panel").forEach((panel) => panel.classList.toggle("active", panel.id === `view-${valid}`));
  $$(".nav-link").forEach((button) => button.classList.toggle("active", button.dataset.view === valid));
  const labels = { overview: "Overview", inbox: "Ticket inbox", risk: "Refund risk", policy: "Policy assistant" };
  $("#breadcrumb-current").textContent = labels[valid];
}

function toast(text) {
  const element = document.createElement("div");
  element.className = "toast";
  element.textContent = text;
  $("#toast-region").append(element);
  window.setTimeout(() => element.remove(), 2600);
}

function initialize() {
  renderTickets();
  renderPolicies();

  $$(".nav-link").forEach((button) => button.addEventListener("click", () => showView(button.dataset.view)));
  $$("[data-open-inbox]").forEach((button) => button.addEventListener("click", () => showView("inbox")));
  $$("[data-open-policy]").forEach((button) => button.addEventListener("click", () => showView("policy")));
  $$(".filter-chip").forEach((button) => button.addEventListener("click", () => {
    state.activeFilter = button.dataset.filter;
    $$(".filter-chip").forEach((chip) => chip.classList.toggle("selected", chip === button));
    renderTickets();
  }));
  const search = (value) => {
    state.query = value;
    $("#inbox-search").value = value;
    renderTickets();
  };
  $("#global-search").addEventListener("input", (event) => search(event.target.value));
  $("#inbox-search").addEventListener("input", (event) => {
    state.query = event.target.value;
    $("#global-search").value = event.target.value;
    renderTickets();
  });
  $("#global-search").addEventListener("keydown", (event) => {
    if (event.key === "Enter") showView("inbox");
  });
  document.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      $("#global-search").focus();
    }
    if (event.key === "Escape" && $("#ticket-drawer").classList.contains("open")) closeTicket();
  });

  $("#close-drawer").addEventListener("click", closeTicket);
  $("#drawer-backdrop").addEventListener("click", closeTicket);
  $("#resolve-ticket").addEventListener("click", () => {
    const ticket = state.tickets.find((item) => item.id === state.selectedId);
    if (!ticket) return;
    ticket.status = ticket.status === "Resolved" ? "Open" : "Resolved";
    renderTickets();
    openTicket(ticket.id);
    toast(ticket.status === "Resolved" ? `${ticket.id} marked resolved.` : `${ticket.id} reopened.`);
  });
  $("#refresh-reply").addEventListener("click", () => {
    const ticket = state.tickets.find((item) => item.id === state.selectedId);
    if (ticket) $("#reply-draft").value = makeReply(ticket);
  });
  $("#copy-reply").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("#reply-draft").value);
      toast("Reply draft copied to clipboard.");
    } catch (error) {
      $("#reply-draft").focus();
      $("#reply-draft").select();
      toast("Clipboard unavailable here. Reply selected — copy it manually.");
    }
  });
  $("#drawer-policy-link").addEventListener("click", () => {
    const ticket = state.tickets.find((item) => item.id === state.selectedId);
    closeTicket();
    showView("policy");
    if (ticket) $("#policy-question").value = `What should I do about this ${ticket.issue.toLowerCase()} report?`;
    $("#policy-question").focus();
  });
  $("#policy-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const field = $("#policy-question");
    askPolicy(field.value);
    field.value = "";
    field.focus();
  });
  $("#policy-question").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      $("#policy-form").requestSubmit();
    }
  });
  $("#chat-thread").addEventListener("click", (event) => {
    const button = event.target.closest("[data-policy-draft]");
    if (!button) return;
    const policy = POLICIES.find((item) => item.id === button.dataset.policyDraft);
    const ticket = state.tickets.find((item) => item.id === state.selectedId);
    const draft = ticket ? `${makeReply(ticket)}\n\n${policy.answer}` : policy.answer;
    $("#chat-thread").append(Object.assign(document.createElement("div"), { className: "chat-message assistant-message", innerHTML: `<div class="message-avatar">✳</div><div class="message-content"><div class="message-meta">DRAFT PREVIEW</div><div class="policy-answer"><p>${safeText(draft)}</p></div></div>` }));
    $("#chat-thread").scrollTop = $("#chat-thread").scrollHeight;
  });
  $$(".suggestion-chip").forEach((button) => button.addEventListener("click", () => askPolicy(button.dataset.question)));
  $("#clear-chat").addEventListener("click", () => {
    $("#chat-thread").innerHTML = `<div class="chat-message assistant-message"><div class="message-avatar">✳</div><div class="message-content"><div class="message-meta">CARE ASSISTANT <span>·</span> JUST NOW</div><p>Ask a question about a sample care policy. I’ll show the source or recommend a human handoff.</p><div class="suggestion-row"><button class="suggestion-chip" data-question="What should I do about a missing item?">Missing item</button><button class="suggestion-chip" data-question="When can a late delivery be reviewed?">Late delivery</button><button class="suggestion-chip" data-question="How are refunds issued?">Refund timing</button></div></div></div>`;
    $$(".suggestion-chip").forEach((button) => button.addEventListener("click", () => askPolicy(button.dataset.question)));
  });
}

initialize();
