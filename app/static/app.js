/**
 * AI Support Ticket Analyzer - Frontend Application Logic
 */

const API_BASE = '/api/v1/tickets';
let currentTickets = [];
let selectedTicketId = null;

// DOM Elements
const ticketsGrid = document.getElementById('tickets-grid');
const loadingState = document.getElementById('tickets-loading');
const emptyState = document.getElementById('tickets-empty');

// Filter Inputs
const filterSearch = document.getElementById('filter-search');
const filterStatus = document.getElementById('filter-status');
const filterCategory = document.getElementById('filter-category');
const filterPriority = document.getElementById('filter-priority');
const btnResetFilters = document.getElementById('btn-reset-filters');

// Form Modal Elements
const modalTicketForm = document.getElementById('modal-ticket-form');
const ticketForm = document.getElementById('ticket-form');
const formModalTitle = document.getElementById('form-modal-title');
const formTicketId = document.getElementById('form-ticket-id');
const formTitle = document.getElementById('form-title');
const formDescription = document.getElementById('form-description');
const formStatus = document.getElementById('form-status');
const formCategory = document.getElementById('form-category');
const formPriority = document.getElementById('form-priority');
const formAutoAnalyze = document.getElementById('form-auto-analyze');
const autoAnalyzeContainer = document.getElementById('auto-analyze-container');

// Detail Modal Elements
const modalTicketDetail = document.getElementById('modal-ticket-detail');
const detailId = document.getElementById('detail-id');
const detailTitle = document.getElementById('detail-title');
const detailDate = document.getElementById('detail-date');
const detailDescription = document.getElementById('detail-description');
const detailBadgeStatus = document.getElementById('detail-badge-status');
const detailBadgePriority = document.getElementById('detail-badge-priority');
const detailBadgeCategory = document.getElementById('detail-badge-category');
const detailAiCategory = document.getElementById('detail-ai-category');
const detailAiPriority = document.getElementById('detail-ai-priority');
const detailAiSummary = document.getElementById('detail-ai-summary');
const detailAiResponse = document.getElementById('detail-ai-response');

const btnOpenCreate = document.getElementById('btn-open-create');
const btnReanalyze = document.getElementById('btn-reanalyze');
const btnCopyResponse = document.getElementById('btn-copy-response');
const btnDetailDelete = document.getElementById('btn-detail-delete');
const btnDetailEdit = document.getElementById('btn-detail-edit');

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
    fetchStats();
    fetchTickets();
    setupEventListeners();
});

function setupEventListeners() {
    // Nav & Create Buttons
    btnOpenCreate.addEventListener('click', openCreateModal);
    document.getElementById('nav-new-ticket').addEventListener('click', openCreateModal);

    // Filters
    filterSearch.addEventListener('input', debounce(fetchTickets, 300));
    filterStatus.addEventListener('change', fetchTickets);
    filterCategory.addEventListener('change', fetchTickets);
    filterPriority.addEventListener('change', fetchTickets);
    btnResetFilters.addEventListener('click', resetFilters);

    // Form Submission
    ticketForm.addEventListener('submit', handleFormSubmit);

    // AI Re-analysis Trigger
    btnReanalyze.addEventListener('click', triggerAIReanalysis);

    // Copy Button
    btnCopyResponse.addEventListener('click', copySuggestedResponse);

    // Delete & Edit inside detail modal
    btnDetailDelete.addEventListener('click', handleDeleteSelectedTicket);
    btnDetailEdit.addEventListener('click', openEditModalFromDetail);

    // Close Modal Buttons
    document.querySelectorAll('.close-modal').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const modalId = e.currentTarget.getAttribute('data-modal');
            closeModal(document.getElementById(modalId));
        });
    });

    // Close Modal on backdrop click
    document.querySelectorAll('.modal-backdrop').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal(modal);
        });
    });
}

// Fetch Aggregated Metrics
async function fetchStats() {
    try {
        const res = await fetch(`${API_BASE}/stats/summary`);
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById('stat-total').innerText = data.total_tickets;
        document.getElementById('stat-open').innerText = data.open_tickets;
        document.getElementById('stat-in-progress').innerText = data.in_progress_tickets;
        document.getElementById('stat-analyzed').innerText = data.analyzed_count;
    } catch (err) {
        console.error("Error fetching stats:", err);
    }
}

// Fetch Tickets List
async function fetchTickets() {
    showLoading(true);
    try {
        const params = new URLSearchParams();
        if (filterSearch.value.trim()) params.append('search', filterSearch.value.trim());
        if (filterStatus.value) params.append('status', filterStatus.value);
        if (filterCategory.value) params.append('category', filterCategory.value);
        if (filterPriority.value) params.append('priority', filterPriority.value);

        const res = await fetch(`${API_BASE}?${params.toString()}`);
        if (!res.ok) throw new Error('Failed to fetch tickets');
        
        currentTickets = await res.json();
        renderTickets(currentTickets);
    } catch (err) {
        showToast(`Error: ${err.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

// Render Ticket Cards
function renderTickets(tickets) {
    ticketsGrid.innerHTML = '';

    if (!tickets || tickets.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }
    emptyState.classList.add('hidden');

    tickets.forEach(ticket => {
        const card = document.createElement('div');
        card.className = 'ticket-card';
        card.onclick = () => openDetailModal(ticket.id);

        const statusClass = getStatusClass(ticket.status);
        const priorityClass = getPriorityClass(ticket.priority);

        const formattedDate = new Date(ticket.created_at).toLocaleDateString(undefined, {
            month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
        });

        const aiSummaryHtml = ticket.ai_summary 
            ? `<div class="ai-snippet"><i class="fa-solid fa-sparkles"></i> <strong>AI Summary:</strong> ${escapeHtml(ticket.ai_summary)}</div>`
            : '';

        card.innerHTML = `
            <div>
                <div class="ticket-card-header">
                    <div class="ticket-badges">
                        <span class="badge ${statusClass}">${escapeHtml(ticket.status)}</span>
                        <span class="badge ${priorityClass}">${escapeHtml(ticket.priority)}</span>
                        <span class="badge badge-category">${escapeHtml(ticket.category)}</span>
                    </div>
                </div>
                <h3 class="ticket-card-title">${escapeHtml(ticket.title)}</h3>
                <p class="ticket-card-desc">${escapeHtml(ticket.description)}</p>
                ${aiSummaryHtml}
            </div>
            <div class="ticket-card-footer">
                <span>#TICK-${ticket.id}</span>
                <span><i class="fa-regular fa-clock"></i> ${formattedDate}</span>
            </div>
        `;

        ticketsGrid.appendChild(card);
    });
}

// Open Detail Modal & Load Data
async function openDetailModal(id) {
    selectedTicketId = id;
    try {
        const res = await fetch(`${API_BASE}/${id}`);
        if (!res.ok) throw new Error('Could not load ticket details');
        const ticket = await res.json();

        detailId.innerText = `#TICK-${ticket.id}`;
        detailTitle.innerText = ticket.title;
        detailDescription.innerText = ticket.description;
        
        const formattedDate = new Date(ticket.created_at).toLocaleString();
        detailDate.innerHTML = `<i class="fa-regular fa-clock"></i> Created: ${formattedDate}`;

        // Badges
        detailBadgeStatus.innerText = ticket.status;
        detailBadgeStatus.className = `badge ${getStatusClass(ticket.status)}`;

        detailBadgePriority.innerText = ticket.priority;
        detailBadgePriority.className = `badge ${getPriorityClass(ticket.priority)}`;

        detailBadgeCategory.innerText = ticket.category;
        detailBadgeCategory.className = 'badge badge-category';

        // AI Data
        detailAiCategory.innerText = ticket.category;
        detailAiPriority.innerText = ticket.priority;
        detailAiSummary.innerText = ticket.ai_summary || "No AI summary generated yet. Click 'Re-Analyze with AI' to process.";
        detailAiResponse.value = ticket.ai_suggested_response || "";

        openModal(modalTicketDetail);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// AI Reanalysis
async function triggerAIReanalysis() {
    if (!selectedTicketId) return;
    btnReanalyze.disabled = true;
    btnReanalyze.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Analyzing...';

    try {
        const res = await fetch(`${API_BASE}/${selectedTicketId}/analyze`, { method: 'POST' });
        if (!res.ok) throw new Error('AI analysis failed');
        
        const updatedTicket = await res.json();
        showToast('AI analysis completed successfully!', 'success');
        
        // Update UI
        detailAiCategory.innerText = updatedTicket.category;
        detailAiPriority.innerText = updatedTicket.priority;
        detailAiSummary.innerText = updatedTicket.ai_summary;
        detailAiResponse.value = updatedTicket.ai_suggested_response;
        
        fetchStats();
        fetchTickets();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btnReanalyze.disabled = false;
        btnReanalyze.innerHTML = '<i class="fa-solid fa-rotate"></i> Re-Analyze with AI';
    }
}

// Form Handlers
function openCreateModal() {
    formModalTitle.innerHTML = '<i class="fa-solid fa-plus-circle"></i> Create Support Ticket';
    formTicketId.value = '';
    formTitle.value = '';
    formDescription.value = '';
    formStatus.value = 'Open';
    formCategory.value = 'General';
    formPriority.value = 'Medium';
    autoAnalyzeContainer.classList.remove('hidden');
    openModal(modalTicketForm);
}

function openEditModalFromDetail() {
    closeModal(modalTicketDetail);
    const ticket = currentTickets.find(t => t.id === selectedTicketId);
    if (!ticket) return;

    formModalTitle.innerHTML = '<i class="fa-solid fa-pen"></i> Edit Support Ticket';
    formTicketId.value = ticket.id;
    formTitle.value = ticket.title;
    formDescription.value = ticket.description;
    formStatus.value = ticket.status;
    formCategory.value = ticket.category;
    formPriority.value = ticket.priority;
    autoAnalyzeContainer.classList.add('hidden'); // hidden on manual edit
    openModal(modalTicketForm);
}

async function handleFormSubmit(e) {
    e.preventDefault();
    const id = formTicketId.value;
    const isEdit = Boolean(id);

    const payload = {
        title: formTitle.value.trim(),
        description: formDescription.value.trim(),
        status: formStatus.value,
        category: formCategory.value,
        priority: formPriority.value,
    };

    if (!isEdit) {
        payload.auto_analyze = formAutoAnalyze.checked;
    }

    try {
        const url = isEdit ? `${API_BASE}/${id}` : API_BASE;
        const method = isEdit ? 'PUT' : 'POST';

        const res = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || 'Failed to save ticket');
        }

        showToast(isEdit ? 'Ticket updated successfully!' : 'Ticket created successfully!', 'success');
        closeModal(modalTicketForm);
        fetchStats();
        fetchTickets();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Delete Selected Ticket
async function handleDeleteSelectedTicket() {
    if (!selectedTicketId) return;
    if (!confirm('Are you sure you want to delete this ticket? This action cannot be undone.')) return;

    try {
        const res = await fetch(`${API_BASE}/${selectedTicketId}`, { method: 'DELETE' });
        if (!res.ok) throw new Error('Failed to delete ticket');

        showToast('Ticket deleted successfully.', 'success');
        closeModal(modalTicketDetail);
        fetchStats();
        fetchTickets();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Helper Utilities
function resetFilters() {
    filterSearch.value = '';
    filterStatus.value = '';
    filterCategory.value = '';
    filterPriority.value = '';
    fetchTickets();
}

function copySuggestedResponse() {
    if (!detailAiResponse.value) return;
    navigator.clipboard.writeText(detailAiResponse.value);
    showToast('Suggested response copied to clipboard!', 'success');
}

function openModal(modal) { modal.classList.remove('hidden'); }
function closeModal(modal) { modal.classList.add('hidden'); }
function showLoading(show) { loadingState.classList.toggle('hidden', !show); }

function getStatusClass(status) {
    switch (status) {
        case 'Open': return 'badge-open';
        case 'In Progress': return 'badge-progress';
        case 'Resolved': return 'badge-resolved';
        case 'Closed': return 'badge-closed';
        default: return 'badge-open';
    }
}

function getPriorityClass(priority) {
    switch (priority) {
        case 'Low': return 'badge-low';
        case 'Medium': return 'badge-medium';
        case 'High': return 'badge-high';
        case 'Urgent': return 'badge-urgent';
        default: return 'badge-medium';
    }
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
}

function debounce(func, wait) {
    let timeout;
    return function (...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}
