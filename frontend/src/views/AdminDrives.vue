<script setup>
import { ref, onMounted, computed } from "vue"
import API from "@/services/api"
import AdminNavbar from "@/views/AdminNavbar.vue"

const allJobs = ref([])
const loading = ref(true)
const searchQuery = ref("")
const statusFilter = ref("All")

// Modal State
const isModalOpen = ref(false)
const selectedJob = ref(null)

// --- Data Fetching ---
// We hit /api/company/jobs because your CompanyJobsAPI class 
// is the one configured to show ALL jobs to admins.
async function fetchAllDrives() {
  loading.value = true
  try {
    const res = await API.get("/api/company/jobs") 
    allJobs.value = res.data
  } catch (err) {
    console.error("Failed to fetch drives", err)
  } finally {
    loading.value = false
  }
}

// --- Action Logic ---
async function updateStatus(jobId, newStatus) {
  try {
    await API.put(`/api/admin/jobs/approve/${jobId}`, { status: newStatus })
    const job = allJobs.value.find(j => j.id === jobId)
    if (job) job.status = newStatus
    if (isModalOpen.value) closeModal()
  } catch (err) {
    alert("Action failed: " + err.response?.data?.message)
  }
}

function openDetails(job) {
  selectedJob.value = job
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
  selectedJob.value = null
}

onMounted(fetchAllDrives)

// --- Computed Logic ---
const pendingDrives = computed(() => allJobs.value.filter(j => j.status === 'Pending'))

const filteredRegistry = computed(() => {
  return allJobs.value.filter(job => {
    const matchesSearch = job.title.toLowerCase().includes(searchQuery.value.toLowerCase()) || 
                          job.company.toLowerCase().includes(searchQuery.value.toLowerCase());
    const matchesStatus = statusFilter.value === "All" || job.status === statusFilter.value;
    return matchesSearch && matchesStatus;
  });
})

const stats = computed(() => [
  { label: 'Total Drives', count: allJobs.value.length, color: 'blue' },
  { label: 'Pending', count: pendingDrives.value.length, color: 'gold' },
  { label: 'Approved', count: allJobs.value.filter(j => j.status === 'Approved').length, color: 'green' }
])
</script>

<template>
  <div class="admin-layout">
    <AdminNavbar />

    <main class="admin-content">
      <header class="page-header">
        <div>
          <h1 class="brand-text">Placement Command Center</h1>
          <p class="subtitle">Review and manage platform-wide placement drives.</p>
        </div>
        
        <div class="stats-grid">
          <div v-for="stat in stats" :key="stat.label" class="stat-card" :class="stat.color">
            <span class="stat-label">{{ stat.label }}</span>
            <span class="stat-value">{{ loading ? '...' : stat.count }}</span>
          </div>
        </div>
      </header>

      <section v-if="pendingDrives.length > 0" class="card-section highlight-pending">
        <div class="section-header">
          <h2>Pending Approval</h2>
          <span class="badge gold">{{ pendingDrives.length }} NEW REQUESTS</span>
        </div>

        <div class="pending-requests-list">
          <div v-for="job in pendingDrives" :key="job.id" class="pending-request-card">
            <div class="job-header">
              <h3 class="drive-title">{{ job.title }}</h3>
              <span class="company-name">{{ job.company }}</span>
            </div>

            <div class="job-meta">
              <span class="meta-item">📍 {{ job.location || 'Not Specified' }}</span>
              <span class="meta-item text-emerald">💰 {{ job.package }} LPA</span>
            </div>

            <div class="action-row">
              <button class="btn-review-details" @click="openDetails(job)">
                Review Details
              </button>
              <div class="decision-buttons">
                <button class="btn-approve-large" @click="updateStatus(job.id, 'Approved')">
                  Approve
                </button>
                <button class="btn-reject-large" @click="updateStatus(job.id, 'Rejected')">
                  Reject
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="card-section">
        <div class="section-header registry-header">
          <h2>Drive Registry</h2>
          <div class="table-controls">
            <input v-model="searchQuery" type="text" placeholder="Search title or company..." class="search-input" />
            <select v-model="statusFilter" class="status-select">
              <option value="All">All Statuses</option>
              <option value="Approved">Approved</option>
              <option value="Pending">Pending</option>
              <option value="Closed">Closed</option>
            </select>
          </div>
        </div>

        <table v-if="!loading && filteredRegistry.length > 0" class="admin-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Job Info</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="job in filteredRegistry" :key="job.id" class="registry-row">
              <td>#{{ job.id }}</td>
              <td>
                <div class="job-info">
                  <span class="job-title">{{ job.title }}</span>
                  <span class="company-name">{{ job.company }}</span>
                </div>
              </td>
              <td>
                <span class="status-tag" :class="job.status.toLowerCase()">{{ job.status }}</span>
              </td>
              <td>
                <button class="btn-view" @click="openDetails(job)">View</button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else-if="!loading" class="empty-state">No drives found matching criteria.</div>
      </section>

      <transition name="fade">
        <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
          <div class="modal-card">
            <header class="modal-header">
              <h3>Review Drive: {{ selectedJob.title }}</h3>
              <button class="close-btn" @click="closeModal">&times;</button>
            </header>
            <div class="modal-body">
              <div class="detail-grid">
                <div class="detail-item"><label>Company</label><span>{{ selectedJob.company }}</span></div>
                <div class="detail-item"><label>Location</label><span>{{ selectedJob.location }}</span></div>
                <div class="detail-item"><label>Package</label><span class="text-emerald">{{ selectedJob.package }} LPA</span></div>
                <div class="detail-item"><label>Min CGPA</label><span>{{ selectedJob.eligibility_cgpa }}</span></div>
              </div>
              <div class="detail-section">
                <label>Eligible Branches</label>
                <p>{{ selectedJob.eligibility_branch }}</p>
              </div>
              <div class="detail-section">
                <label>Description</label>
                <div class="desc-box">{{ selectedJob.description }}</div>
              </div>
            </div>
            <footer class="modal-footer">
              <template v-if="selectedJob.status === 'Pending'">
                <button class="btn-approve" @click="updateStatus(selectedJob.id, 'Approved')">Approve Job</button>
                <button class="btn-reject" @click="updateStatus(selectedJob.id, 'Rejected')">Reject Job</button>
              </template>
              <button class="btn-cancel" @click="closeModal">Close</button>
            </footer>
          </div>
        </div>
      </transition>
    </main>
  </div>
</template>

<style scoped>
/* --- Main Layout & Theme --- */
.admin-layout { 
  display: flex; 
  min-height: 100vh; 
  background-color: #0f172a; 
}

.admin-content { 
  flex: 1; 
  padding: 40px; 
  color: #f8fafc; 
  font-family: 'Inter', sans-serif; 
  max-width: 1400px; 
  margin: 0 auto; 
}

.brand-text { 
  color: #10b981; 
  font-size: 1.8rem; 
  font-weight: 800; 
  letter-spacing: -0.5px; 
}

/* --- Stats Cards --- */
.stats-grid { 
  display: flex; 
  gap: 20px; 
  margin-bottom: 40px;
}

.stat-card { 
  background: #1e293b; 
  padding: 20px 30px; 
  border-radius: 12px; 
  border: 1px solid #334155; 
  min-width: 160px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.stat-label { 
  display: block; 
  color: #94a3b8; 
  font-size: 0.75rem; 
  text-transform: uppercase; 
  font-weight: 700; 
  margin-bottom: 8px;
}

.stat-value { 
  font-size: 1.8rem; 
  font-weight: 800; 
  display: block; 
}

.stat-card.blue .stat-value { color: #38bdf8; }
.stat-card.gold .stat-value { color: #fbbf24; }
.stat-card.green .stat-value { color: #10b981; }

/* --- Table & Registry --- */
.card-section { 
  background: #1e293b; 
  border: 1px solid #334155; 
  border-radius: 12px; 
  padding: 24px; 
  margin-bottom: 30px; 
}

.registry-header { 
  display: flex;
  justify-content: space-between; 
  align-items: center;
  margin-bottom: 25px;
}

.table-controls { 
  display: flex; 
  gap: 12px; 
}

.search-input, .status-select { 
  background: #0f172a; 
  border: 1px solid #334155; 
  color: white; 
  padding: 10px 16px; 
  border-radius: 8px; 
  font-size: 0.9rem; 
}

.admin-table { 
  width: 100%; 
  border-collapse: separate; 
  border-spacing: 0 10px; 
}

.admin-table th {
  text-align: left;
  padding: 0 20px 10px 20px;
  color: #94a3b8;
  font-size: 0.8rem;
  text-transform: uppercase;
}

.registry-row td { 
  background: #0f172a; 
  padding: 20px; 
  border-top: 1px solid #334155; 
  border-bottom: 1px solid #334155; 
}

.registry-row td:first-child { 
  border-radius: 10px 0 0 10px; 
  border-left: 1px solid #334155; 
}

.registry-row td:last-child { 
  border-radius: 0 10px 10px 0; 
  border-right: 1px solid #334155; 
}

.job-info { display: flex; flex-direction: column; }
.job-title { font-weight: 700; color: #f8fafc; font-size: 1rem; }
.company-name { font-size: 0.85rem; color: #10b981; margin-top: 2px; }

/* --- Status Tags --- */
.status-tag { 
  padding: 6px 12px; 
  border-radius: 6px; 
  font-size: 0.75rem; 
  font-weight: 700; 
  text-transform: uppercase; 
}

.status-tag.approved { background: rgba(16, 185, 129, 0.1); color: #10b981; }
.status-tag.pending { background: rgba(251, 191, 36, 0.1); color: #fbbf24; }
.status-tag.closed { background: rgba(148, 163, 184, 0.1); color: #94a3b8; }

/* --- Buttons --- */
button { 
  cursor: pointer; 
  border: none; 
  border-radius: 8px; 
  font-weight: 700; 
  transition: all 0.2s; 
}

.btn-view { 
  background: rgba(16, 185, 129, 0.1); 
  border: 1px solid #10b981; 
  color: #10b981; 
  padding: 6px 16px; 
}

.btn-view:hover { 
  background: #10b981; 
  color: #064e3b; 
}

/* --- Modal Enhancement --- */
.modal-header {
  display: flex;
  justify-content: space-between; /* Pushes title to left and cross to right */
  align-items: center;
  margin-bottom: 20px;
  border-bottom: 1px solid #334155;
  padding-bottom: 15px;
}
.close-btn {
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 1.5rem; /* Adjusted for better visibility */
  cursor: pointer;
  padding: 0;
  line-height: 1;
  transition: color 0.2s;
}

.close-btn:hover {
  color: #ef4444; /* Turns red on hover */
}

/* --- Action Button Refinements --- */
.modal-footer {
  margin-top: 25px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  border-top: 1px solid #334155;
  padding-top: 20px;
}

/* Red themed buttons as requested */
.btn-reject, .btn-cancel {
  background: #ef4444 !important; /* Forces red background */
  color: white !important;
  padding: 10px 24px;
  font-weight: 700;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-reject:hover, .btn-cancel:hover {
  opacity: 0.9;
  background: #dc2626 !important; /* Slightly darker red on hover */
}

/* If you want Approve to stay green for contrast, keep this: */
.btn-approve {
  background: #10b981;
  color: #064e3b;
  padding: 10px 24px;
  font-weight: 700;
}
.modal-overlay { 
  position: fixed; 
  inset: 0; 
  background: rgba(2, 6, 23, 0.85); 
  backdrop-filter: blur(8px); 
  display: flex; 
  align-items: center; 
  justify-content: center; 
  z-index: 1000; 
}

.modal-card { 
  background: #1e293b; 
  width: 90%; 
  max-width: 650px; 
  padding: 35px; 
  border-radius: 16px; 
  border: 1px solid #334155; 
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

.detail-grid { 
  display: grid; 
  grid-template-columns: 1fr 1fr; 
  gap: 20px; 
  background: #0f172a; 
  padding: 20px; 
  border-radius: 12px; 
  margin: 20px 0; 
}

.detail-item label { 
  display: block; 
  font-size: 0.7rem; 
  color: #64748b; 
  text-transform: uppercase; 
  margin-bottom: 5px;
  font-weight: 800;
}

.detail-item span { 
  color: #f8fafc; 
  font-weight: 600; 
  font-size: 1rem;
}

.desc-box { 
  background: #0f172a; 
  padding: 15px; 
  border-radius: 10px; 
  color: #cbd5e1; 
  font-size: 0.95rem; 
  line-height: 1.6;
  white-space: pre-line;
  border: 1px solid #1e293b;
}
/* --- Pending Approval Section Styling --- */
.highlight-pending {
  border: 1px solid rgba(251, 191, 36, 0.3); /* Subtle gold border */
  background: linear-gradient(145deg, #1e293b, #161e2e);
}

.pending-request-card {
  background: #0f172a;
  padding: 24px;
  border-radius: 12px;
  border: 1px solid #334155;
  margin-bottom: 20px;
}

.drive-title {
  font-size: 1.5rem;
  font-weight: 800;
  color: #f8fafc;
  margin-bottom: 4px;
}

.company-name {
  color: #94a3b8;
  font-size: 1rem;
  display: block;
  margin-bottom: 12px;
}

.job-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  font-weight: 600;
}

/* --- Action Row Styling --- */
.action-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid #1e293b;
  padding-top: 15px;
}

.btn-review-details {
  background: #f8fafc;
  color: #0f172a;
  padding: 8px 16px;
  font-weight: 700;
  border-radius: 6px;
}

.decision-buttons {
  display: flex;
  gap: 12px;
}

.btn-approve-large {
  background: #10b981;
  color: #064e3b;
  padding: 10px 24px;
}

.btn-reject-large {
  background: #ef4444 !important; /* Matches logout/blacklist red */
  color: white !important;
  padding: 10px 24px;
}

.fade-enter-active, .fade-leave-active { transition: opacity 0.3s, transform 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: scale(0.95); }
</style>
