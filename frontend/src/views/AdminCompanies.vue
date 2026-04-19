<script setup>
import { ref, onMounted, computed } from "vue"
import API from "@/services/api"
import AdminNavbar from "@/views/AdminNavbar.vue"

const companies = ref([])
const loading = ref(true)
const searchQuery = ref("")

// --- Modal State ---
const isModalOpen = ref(false)
const selectedCompany = ref(null)

// --- Data Fetching ---
async function fetchCompanies() {
  loading.value = true
  try {
    const res = await API.get("/api/admin/companies") 
    companies.value = res.data
  } catch (err) {
    console.error("Failed to fetch companies", err)
  } finally {
    loading.value = false
  }
}

// --- Approval Logic & Action Validation ---
async function updateApprovalStatus(companyId, newStatus) {
  // 🔴 ACTION VALIDATION: Prevent accidental destructive clicks
  const isConfirmed = confirm(`Are you sure you want to change this company's status to ${newStatus}?`)
  if (!isConfirmed) return // Stop execution if admin clicks 'Cancel'

  try {
    const res = await API.put(`/api/admin/companies/approve/${companyId}`, { 
      status: newStatus 
    })
    
    const company = companies.value.find(c => c.id === companyId)
    if (company) company.approval_status = newStatus
    
    if (isModalOpen.value) closeModal()
  } catch (err) {
    alert("Action failed: " + (err.response?.data?.message || "Server Error"))
  }
}

function openDetails(company) {
  selectedCompany.value = company
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
  selectedCompany.value = null
}

onMounted(fetchCompanies)

const filteredCompanies = computed(() => {
  return companies.value.filter(c => 
    c.company_name.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})
</script>

<template>
  <div class="admin-layout">
    <AdminNavbar />

    <main class="admin-content">
      <header class="page-header">
        <div>
          <h1 class="brand-text">Company Management</h1>
          <p class="subtitle">Review and verify corporate partners on the platform.</p>
        </div>
      </header>

      <section class="card-section">
        <div class="section-header">
          <h2>Registered Companies</h2>
          <div class="table-controls">
            <input v-model="searchQuery" type="text" placeholder="Search company name..." class="search-input" />
          </div>
        </div>

        <table v-if="!loading" class="admin-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Company Name</th>
              <th>Status</th>
              <th class="text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="company in filteredCompanies" :key="company.id" class="registry-row">
              <td class="id-cell">#{{ company.id }}</td>
              <td>
                <div class="company-info">
                  <span class="name-text">{{ company.company_name }}</span>
                  <span class="email-subtext">{{ company.email }}</span>
                </div>
              </td>
              <td>
                <span class="status-tag" :class="company.approval_status.toLowerCase()">
                  {{ company.approval_status }}
                </span>
              </td>
              <td class="action-cell">
                <button class="btn-view" @click="openDetails(company)">Review Profile</button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else class="loading-container">Loading company registry...</div>
      </section>

      <transition name="fade">
        <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
          <div class="modal-card">
            <header class="modal-header">
              <h3 class="brand-text">Verify Partner: {{ selectedCompany.company_name }}</h3>
              <button class="close-btn" @click="closeModal">&times;</button>
            </header>
            
            <div class="modal-body">
              <div class="info-grid">
                <div class="info-item">
                  <label>Email</label>
                  <span>{{ selectedCompany.email }}</span>
                </div>
                <div class="info-item">
                  <label>Website</label>
                  <span class="url-text">{{ selectedCompany.website || 'N/A' }}</span>
                </div>
                <div class="info-item">
                  <label>Industry</label>
                  <span>{{ selectedCompany.industry || 'Tech' }}</span>
                </div>
                <div class="info-item">
                  <label>Current Status</label>
                  <span class="status-val">{{ selectedCompany.approval_status }}</span>
                </div>
              </div>
              <div class="info-section">
                <label>Company Overview</label>
                <div class="content-box">{{ selectedCompany.description || 'No description provided.' }}</div>
              </div>
            </div>

            <footer class="modal-footer">
              <template v-if="selectedCompany.approval_status === 'Pending'">
                <button class="btn-approve" @click="updateApprovalStatus(selectedCompany.id, 'Approved')">
                  Approve Company
                </button>
                <button class="btn-reject" @click="updateApprovalStatus(selectedCompany.id, 'Rejected')">
                  Reject Company
                </button>
              </template>

              <button 
                v-else-if="selectedCompany.approval_status === 'Blacklisted'" 
                class="btn-unblock" 
                @click="updateApprovalStatus(selectedCompany.id, 'Approved')"
              >
                🔓 Unblock Company
              </button>

              <button 
                v-else-if="selectedCompany.approval_status === 'Approved'" 
                class="btn-blacklist" 
                @click="updateApprovalStatus(selectedCompany.id, 'Blacklisted')"
              >
                🚫 Blacklist Company
              </button>
              
              <button class="btn-close-modal" @click="closeModal">Close</button>
            </footer>
          </div>
        </div>
      </transition>
    </main>
  </div>
</template>

<style scoped>
/* --- Layout & Core Theme --- */
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; overflow-y: auto; }
.brand-text { color: #10b981; font-size: 1.8rem; font-weight: 800; letter-spacing: -0.5px; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 4px; font-size: 0.95rem; }

/* --- Registry Section --- */
.card-section { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; margin-top: 30px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; }
h2 { font-size: 1.25rem; font-weight: 600; color: #f1f5f9; margin: 0; }
.search-input { background: #0f172a; border: 1px solid #334155; color: white; padding: 10px 16px; border-radius: 8px; width: 320px; outline: none; transition: border-color 0.2s; }
.search-input:focus { border-color: #10b981; }

/* --- Table --- */
.admin-table { width: 100%; border-collapse: separate; border-spacing: 0 10px; }
.admin-table th { text-align: left; padding: 0 16px 10px 16px; color: #64748b; font-size: 0.75rem; text-transform: uppercase; font-weight: 800; }
.text-right { text-align: right !important; }
.registry-row td { background: #0f172a; padding: 18px 16px; border-top: 1px solid #334155; border-bottom: 1px solid #334155; vertical-align: middle; }
.registry-row td:first-child { border-radius: 10px 0 0 10px; border-left: 1px solid #334155; color: #64748b; font-weight: 600;}
.registry-row td:last-child { border-radius: 0 10px 10px 0; border-right: 1px solid #334155; text-align: right; }

.company-info { display: flex; flex-direction: column; gap: 2px; }
.name-text { font-weight: 700; color: #f8fafc; font-size: 1.05rem; }
.email-subtext { font-size: 0.8rem; color: #64748b; }

/* --- Status Tags --- */
.status-tag { padding: 5px 12px; border-radius: 6px; font-size: 0.7rem; font-weight: 800; text-transform: uppercase; display: inline-block; }
.status-tag.approved { background: rgba(16, 185, 129, 0.1); color: #10b981; }
.status-tag.pending { background: rgba(251, 191, 36, 0.1); color: #fbbf24; }
.status-tag.rejected { background: rgba(239, 68, 68, 0.1); color: #ef4444; }
.status-tag.blacklisted { background: rgba(239, 68, 68, 0.1); color: #fca5a5; border: 1px solid #ef4444; }

/* --- Modal Overlay & Card --- */
.modal-overlay { position: fixed; inset: 0; background: rgba(2, 6, 23, 0.85); backdrop-filter: blur(8px); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal-card { background: #1e293b; width: 90%; max-width: 650px; padding: 35px; border-radius: 16px; border: 1px solid #334155; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5); }
.modal-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 15px; margin-bottom: 25px; }
.close-btn { background: none; border: none; color: #94a3b8; font-size: 2rem; cursor: pointer; line-height: 1; transition: color 0.2s; }
.close-btn:hover { color: #ef4444; }

/* --- Modal Body --- */
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; background: #0f172a; padding: 20px; border-radius: 12px; margin-bottom: 25px; }
.info-item label, .info-section label { display: block; font-size: 0.65rem; color: #64748b; text-transform: uppercase; font-weight: 800; margin-bottom: 6px; }
.info-item span { color: #f8fafc; font-weight: 600; font-size: 0.95rem; }
.url-text { word-break: break-all; font-size: 0.85rem; color: #38bdf8; }
.status-val { color: #fbbf24; font-weight: 800; text-transform: uppercase; font-size: 0.8rem !important; }
.content-box { background: #0f172a; padding: 18px; border-radius: 10px; color: #cbd5e1; font-size: 0.95rem; line-height: 1.6; white-space: pre-line; border: 1px solid #1e293b; margin-top: 8px; }

/* --- Buttons --- */
button { cursor: pointer; border: none; font-weight: 800; border-radius: 8px; transition: all 0.2s; font-family: inherit; }
.btn-view { background: transparent; border: 1px solid #10b981; color: #10b981; padding: 8px 16px; font-size: 0.85rem; }
.btn-view:hover { background: rgba(16, 185, 129, 0.1); }

.modal-footer { display: flex; justify-content: flex-end; gap: 12px; border-top: 1px solid #334155; padding-top: 25px; margin-top: 25px; }
.btn-approve, .btn-unblock { background: #10b981; color: #064e3b; padding: 10px 24px; }
.btn-approve:hover, .btn-unblock:hover { background: #059669; transform: translateY(-1px); }

.btn-reject, .btn-blacklist { background: #ef4444; color: white; padding: 10px 24px; border: 1px solid rgba(255, 255, 255, 0.1); }
.btn-reject:hover, .btn-blacklist:hover { background: #dc2626; transform: translateY(-1px); }

.btn-close-modal { background: #334155; color: white; padding: 10px 24px; }
.btn-close-modal:hover { background: #475569; }

/* --- Transitions --- */
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s, transform 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: scale(0.98); }
.loading-container { text-align: center; color: #64748b; padding: 40px; font-style: italic; }
</style>