<script setup>
import { ref, onMounted } from "vue"
import API from "@/services/api"
import { useRouter } from "vue-router"
import { useAuthStore } from "@/stores/auth"
import AdminNavbar from "@/views/AdminNavbar.vue"

const router = useRouter()
const auth = useAuthStore()

const pendingCompanies = ref([])
const pendingJobs = ref([])
const users = ref([])
const processingId = ref(null)

const stats = ref({
  totalStudents: 0,
  totalCompanies: 0,
  totalDrives: 0,
  pendingDrives: 0,
  approvedDrives: 0
});

async function loadStats() {
  try {
    const res = await API.get("/api/admin/stats");
    stats.value = {
      totalStudents: res.data.totalStudents,
      totalCompanies: res.data.totalCompanies,
      totalDrives: res.data.totalDrives,
      approvedDrives: res.data.approvedDrives,
      pendingActions: res.data.pendingActions || 0 
    };
  } catch (err) {
    console.error("Failed to load dashboard stats:", err);
  }
}

async function loadCompanies() {
  try {
    const res = await API.get("/api/company-profiles")
    pendingCompanies.value = res.data.filter(c => c.approval_status === "Pending")
  } catch (err) {
    console.error("Failed to load companies:", err)
  }
}

async function loadJobs() {
  try {
    const res = await API.get("/api/company/jobs")
    pendingJobs.value = res.data.filter(j => j.status === "Pending")
  } catch (err) {
    console.error("Failed to load jobs:", err)
  }
}

async function loadUsers() {
  try {
    const res = await API.get("/api/users")
    users.value = res.data.filter(u => u.email !== "admin@example.com")
  } catch (err) {
    console.error("Failed to load users:", err)
  }
}

async function approveCompany(id, name) {
  if (!confirm(`Are you sure you want to approve ${name}?`)) return
  
  processingId.value = id
  try {
    await API.put(`/api/admin/companies/approve/${id}`, { status: "Approved" });
    await Promise.all([loadCompanies(), loadStats()]);
  } catch (err) {
    alert("Approval failed. Please check server logs.");
  } finally {
    processingId.value = null
  }
}

async function rejectCompany(id, name) {
  if (!confirm(`Are you sure you want to REJECT ${name}? This will notify the company.`)) return
  
  processingId.value = id
  try {
    await API.put(`/api/admin/companies/approve/${id}`, { status: "Rejected" })
    await loadCompanies()
  } catch (err) {
    alert("Rejection failed.");
  } finally {
    processingId.value = null
  }
}

async function approveJob(id, title) {
  if (!confirm(`Approve placement drive: "${title}"?`)) return
  
  processingId.value = id
  try {
    await API.put(`/api/admin/jobs/approve/${id}`, { status: "Approved" });
    await Promise.all([loadJobs(), loadStats()]);
  } catch (err) {
    console.error("Job approval failed:", err);
  } finally {
    processingId.value = null
  }
}

async function rejectJob(id, title) {
  if (!confirm(`Reject placement drive: "${title}"?`)) return
  
  processingId.value = id
  try {
    await API.put(`/api/admin/jobs/approve/${id}`, { status: "Rejected" });
    await loadJobs();
  } catch (err) {
    console.error("Rejection failed:", err);
  } finally {
    processingId.value = null
  }
}

async function toggleUserBlock(id, email, currentStatus) {
  const action = currentStatus ? 'unblock' : 'BLACKLIST';
  if (!confirm(`Are you sure you want to ${action} ${email}?`)) return
  
  processingId.value = id
  try {
    const newStatus = !currentStatus
    await API.put(`/api/admin/user/${id}/blacklist`, { is_blacklisted: newStatus })
    await loadUsers()
  } catch (err) {
    alert("User status update failed.");
  } finally {
    processingId.value = null
  }
}

onMounted(() => {
  loadStats()
  loadCompanies()
  loadJobs()
  loadUsers()
})
</script>

<template>
  <div class="admin-layout">
    <AdminNavbar />

    <main class="admin-content">
      <header class="page-header">
        <div class="header-main">
          <div>
            <h1 class="brand-text">Admin Control Center</h1>
            <p class="subtitle">Platform-wide management and oversight.</p>
          </div>
          
          <div class="stats-grid">
            <div class="stat-card blue">
              <span class="stat-label">Total Students</span>
              <span class="stat-value">{{ stats.totalStudents }}</span>
            </div>
            <div class="stat-card blue">
              <span class="stat-label">Total Companies</span>
              <span class="stat-value">{{ stats.totalCompanies }}</span>
            </div>
            <div class="stat-card green">
              <span class="stat-label">Approved Drives</span>
              <span class="stat-value">{{ stats.approvedDrives }}</span>
            </div>
            <div class="stat-card gold">
              <span class="stat-label">Pending Actions</span>
              <span class="stat-value">{{ pendingCompanies.length + pendingJobs.length }}</span>
            </div>
          </div>
        </div>
      </header>

      <div class="dashboard-content">
        <section class="card-section">
          <div class="section-header">
            <h2>Pending Companies</h2>
            <span class="badge">{{ pendingCompanies.length }}</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>Company Name</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="c in pendingCompanies" :key="c.id">
                <td>{{ c.company_name }}</td>
                <td class="actions">
                  <button 
                    class="btn-approve" 
                    @click="approveCompany(c.id, c.company_name)"
                    :disabled="processingId === c.id"
                  >
                    {{ processingId === c.id ? '...' : 'Approve' }}
                  </button>
                  <button 
                    class="btn-reject" 
                    @click="rejectCompany(c.id, c.company_name)"
                    :disabled="processingId === c.id"
                  >
                    Reject
                  </button>
                </td>
              </tr>
              <tr v-if="pendingCompanies.length === 0">
                <td colspan="2" class="empty">No pending company registrations.</td>
              </tr>
            </tbody>
          </table>
        </section>

        <section class="card-section">
          <div class="section-header">
            <h2>Pending Job Drives</h2>
            <span class="badge">{{ pendingJobs.length }}</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>Job Title</th>
                <th>Company</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="j in pendingJobs" :key="j.id">
                <td>{{ j.title }}</td>
                <td>{{ j.company }}</td>
                <td class="actions">
                  <button 
                    class="btn-approve" 
                    @click="approveJob(j.id, j.title)"
                    :disabled="processingId === j.id"
                  >
                    Approve
                  </button>
                  <button 
                    class="btn-reject" 
                    @click="rejectJob(j.id, j.title)"
                    :disabled="processingId === j.id"
                  >
                    Reject
                  </button>
                </td>
              </tr>
              <tr v-if="pendingJobs.length === 0">
                <td colspan="3" class="empty">No pending placement drives.</td>
              </tr>
            </tbody>
          </table>
        </section>

        <section class="card-section">
          <div class="section-header">
            <h2>User Management</h2>
          </div>
          <table>
            <thead>
              <tr>
                <th>Email Address</th>
                <th>Account Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in users" :key="u.id">
                <td>{{ u.email }}</td>
                <td>
                  <span :class="u.is_blacklisted ? 'tag-red' : 'tag-green'">
                    {{ u.is_blacklisted ? 'Blacklisted' : 'Active' }}
                  </span>
                </td>
                <td>
                  <button 
                    :class="u.is_blacklisted ? 'btn-unblock' : 'btn-blacklist'" 
                    @click="toggleUserBlock(u.id, u.email, u.is_blacklisted)"
                    :disabled="processingId === u.id"
                  >
                    {{ u.is_blacklisted ? 'Unblock User' : 'Blacklist User' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </section>
      </div>
    </main>
  </div>
</template>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; overflow-y: auto; }
.header-main { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 20px; }
.stats-grid { display: flex; gap: 16px; }
.stat-card { background: #1e293b; padding: 16px 24px; border-radius: 12px; border: 1px solid #334155; min-width: 140px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.stat-label { display: block; color: #94a3b8; font-size: 0.7rem; text-transform: uppercase; font-weight: 700; letter-spacing: 0.05em; margin-bottom: 4px; }
.stat-value { font-size: 1.75rem; font-weight: 800; display: block; }
.stat-card.blue .stat-value { color: #38bdf8; }
.stat-card.green .stat-value { color: #10b981; }
.stat-card.gold .stat-value { color: #fbbf24; }
.page-header { margin-bottom: 40px; }
.brand-text { color: #10b981; font-size: 2.25rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 8px; font-size: 1.1rem; }
.card-section { background: #1e293b; border-radius: 12px; border: 1px solid #334155; padding: 24px; margin-bottom: 30px; }
.section-header { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; }
h2 { font-size: 1.25rem; font-weight: 600; color: #f1f5f9; margin: 0; }
.badge { background: #10b981; color: #064e3b; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 9999px; }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; padding: 12px; color: #94a3b8; font-size: 0.8rem; text-transform: uppercase; border-bottom: 1px solid #334155; }
td { padding: 16px 12px; border-bottom: 1px solid #334155; font-size: 0.95rem; }
.empty { text-align: center; color: #64748b; padding: 30px; font-style: italic; }
.actions { display: flex; gap: 8px; }
button { padding: 8px 16px; border-radius: 6px; font-size: 0.85rem; font-weight: 600; cursor: pointer; border: none; transition: 0.2s; }
button:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-approve { background: #10b981; color: #064e3b; }
.btn-reject { background: #334155; color: #f1f5f9; }
.btn-blacklist { background: #ef4444; color: white; }
.btn-unblock { background: #6366f1; color: white; }
.tag-red { color: #ef4444; font-weight: 600; }
.tag-green { color: #10b981; font-weight: 600; }
</style>
