<script setup>
import { onMounted, computed, ref } from "vue"
import { useApplicationStore } from "@/stores/applicationStore"
import StudentSidebar from "@/views/StudentSidebar.vue"

const appStore = useApplicationStore()
const selectedApplication = ref(null)

onMounted(async () => {
  await appStore.fetchApplications()
})

const stats = computed(() => {
  const apps = appStore.applications || []
  return {
    total: apps.length,
    shortlisted: apps.filter(a => a.status === "Shortlisted").length,
    pending: apps.filter(a => a.status === "Applied").length,
    selected: apps.filter(a => a.status === "Selected").length,
    rejected: apps.filter(a => a.status === "Rejected").length,
  }
})

function openApplicationDetails(application) {
  selectedApplication.value = application
}

function closeApplicationDetails() {
  selectedApplication.value = null
}

function formatDateTime(value) {
  if (!value) return "Not available"

  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) return value

  return parsed.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  })
}
</script>

<template>
  <div class="admin-layout">
    <StudentSidebar />

    <main class="admin-content">
      <header class="page-header">
        <div class="header-main">
          <div class="header-text">
            <h1 class="brand-text">My Applications</h1>
            <p class="subtitle">Track your placement drive statuses and history.</p>
          </div>

          <div class="stats-grid">
            <div class="stat-card blue">
              <span class="stat-label">Total Applied</span>
              <span class="stat-value">{{ stats.total }}</span>
            </div>
            <div class="stat-card green">
              <span class="stat-label">Shortlisted</span>
              <span class="stat-value">{{ stats.shortlisted }}</span>
            </div>
            <div class="stat-card gold">
              <span class="stat-label">Applied</span>
              <span class="stat-value">{{ stats.pending }}</span>
            </div>
            <div class="stat-card green">
              <span class="stat-label">Selected</span>
              <span class="stat-value">{{ stats.selected }}</span>
            </div>
          </div>
        </div>
      </header>

      <div class="dashboard-content">
        <section class="card-section">
          <div class="section-header">
            <h2>Application Pipeline</h2>
            <span class="badge">{{ stats.total }}</span>
          </div>

          <div v-if="appStore.loading" class="empty-state">
            <p>Syncing your application history...</p>
          </div>

          <table v-else-if="appStore.applications && appStore.applications.length > 0">
            <thead>
              <tr>
                <th>Job Profile</th>
                <th>Company</th>
                <th>Application ID</th>
                <th>Current Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in appStore.applications" :key="app.application_id">
                <td>
                  <div class="job-title">{{ app.job_title }}</div>
                </td>
                <td>
                  <div class="company-name">{{ app.company || app.company_name }}</div>
                </td>
                <td>
                  <span class="app-id">#{{ app.application_id }}</span>
                </td>
                <td>
                  <span class="status-badge" :class="app.status.toLowerCase()">
                    {{ app.status }}
                  </span>
                </td>
                <td>
                  <button class="btn-secondary" @click="openApplicationDetails(app)">
                    View Details
                  </button>
                </td>
              </tr>
            </tbody>
          </table>

          <div v-else class="empty-state">
            <p>You haven't applied to any placement drives yet. Head to the dashboard to find opportunities!</p>
            <router-link to="/student-dashboard" class="btn-primary browse-link">
              Browse Jobs
            </router-link>
          </div>
        </section>
      </div>

      <div v-if="selectedApplication" class="modal-overlay" @click.self="closeApplicationDetails">
        <div class="modal-content">
          <div class="modal-header">
            <div>
              <h2 class="modal-title">{{ selectedApplication.job_title }}</h2>
              <p class="modal-subtitle">{{ selectedApplication.company || selectedApplication.company_name }}</p>
            </div>
            <button class="icon-button" @click="closeApplicationDetails">&times;</button>
          </div>

          <div class="details-grid">
            <div class="detail-card">
              <span class="detail-label">Application ID</span>
              <span class="detail-value">#{{ selectedApplication.application_id }}</span>
            </div>
            <div class="detail-card">
              <span class="detail-label">Status</span>
              <span class="detail-value">{{ selectedApplication.status }}</span>
            </div>
            <div class="detail-card">
              <span class="detail-label">Applied On</span>
              <span class="detail-value">{{ formatDateTime(selectedApplication.applied_at) }}</span>
            </div>
            <div class="detail-card">
              <span class="detail-label">Interview Mode</span>
              <span class="detail-value">{{ selectedApplication.interview?.mode || "Not scheduled" }}</span>
            </div>
            <div class="detail-card full-width">
              <span class="detail-label">Interview Schedule</span>
              <span class="detail-value">{{ formatDateTime(selectedApplication.interview?.scheduled_at) }}</span>
            </div>
            <div v-if="selectedApplication.interview?.meeting_link" class="detail-card full-width">
              <span class="detail-label">Meeting Link</span>
              <a
                :href="selectedApplication.interview.meeting_link"
                target="_blank"
                rel="noopener noreferrer"
                class="detail-link"
              >
                Open interview link
              </a>
            </div>
            <div class="detail-card full-width">
              <span class="detail-label">Notes</span>
              <span class="detail-value notes-text">{{ selectedApplication.interview?.notes || "No additional notes shared for this application." }}</span>
            </div>
          </div>

          <div class="modal-footer">
            <button class="btn-primary" @click="closeApplicationDetails">Close</button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; font-family: 'Inter', sans-serif; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; margin-left: 260px; overflow-y: auto; }

.page-header { margin-bottom: 40px; }
.header-main { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 20px; }
.brand-text { color: #10b981; font-size: 2.25rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; font-size: 1.1rem; margin-top: 8px; }

.stats-grid { display: flex; gap: 16px; }
.stat-card { background: #1e293b; padding: 16px 24px; border-radius: 12px; border: 1px solid #334155; min-width: 130px; }
.stat-label { display: block; color: #94a3b8; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; margin-bottom: 4px; letter-spacing: 0.05em; }
.stat-value { font-size: 1.75rem; font-weight: 800; display: block; }
.stat-card.blue .stat-value { color: #38bdf8; }
.stat-card.green .stat-value { color: #10b981; }
.stat-card.gold .stat-value { color: #fbbf24; }

.card-section { background: #1e293b; border-radius: 12px; border: 1px solid #334155; padding: 24px; }
.section-header { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; }
h2 { font-size: 1.25rem; font-weight: 600; color: #f1f5f9; margin: 0; }
.badge { background: #10b981; color: #064e3b; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 9999px; }

table { width: 100%; border-collapse: collapse; margin-top: 10px; }
th { text-align: left; padding: 12px; color: #94a3b8; font-size: 0.8rem; text-transform: uppercase; border-bottom: 1px solid #334155; letter-spacing: 0.05em; }
td { padding: 16px 12px; border-bottom: 1px solid #334155; font-size: 0.95rem; vertical-align: middle; }
tr:last-child td { border-bottom: none; }
tr:hover { background: rgba(15, 23, 42, 0.4); }

.job-title { font-weight: 700; color: #f8fafc; font-size: 1.05rem; }
.company-name { color: #94a3b8; font-weight: 500; }
.app-id { color: #64748b; font-family: monospace; font-size: 0.9rem; background: #0f172a; padding: 4px 8px; border-radius: 4px; border: 1px solid #334155; }

.status-badge { font-weight: 700; font-size: 0.85rem; padding: 6px 12px; border-radius: 8px; display: inline-block; }
.status-badge.applied { color: #fbbf24; background: rgba(251, 191, 36, 0.1); }
.status-badge.shortlisted { color: #38bdf8; background: rgba(56, 189, 248, 0.1); }
.status-badge.selected { color: #10b981; background: rgba(16, 185, 129, 0.1); }
.status-badge.rejected { color: #ef4444; background: rgba(239, 68, 68, 0.1); }

.empty-state { text-align: center; color: #64748b; padding: 60px 20px; font-style: italic; background: #0f172a; border-radius: 8px; border: 1px dashed #334155; }
.btn-primary { background: #10b981; color: #064e3b; padding: 10px 20px; border: none; border-radius: 8px; font-weight: 700; cursor: pointer; transition: 0.2s; }
.btn-primary:hover { background: #059669; transform: translateY(-1px); }
.btn-secondary { background: transparent; color: #38bdf8; border: 1px solid #38bdf8; padding: 8px 14px; border-radius: 8px; font-weight: 700; cursor: pointer; transition: 0.2s; }
.btn-secondary:hover { background: rgba(56, 189, 248, 0.1); }
.browse-link { display: inline-block; margin-top: 15px; text-decoration: none; }

.modal-overlay { position: fixed; inset: 0; background: rgba(2, 6, 23, 0.82); backdrop-filter: blur(5px); display: flex; align-items: center; justify-content: center; z-index: 1000; padding: 20px; }
.modal-content { width: min(720px, 100%); background: #1e293b; border: 1px solid #334155; border-radius: 16px; padding: 24px; box-shadow: 0 30px 80px rgba(0, 0, 0, 0.45); }
.modal-header { display: flex; justify-content: space-between; gap: 20px; align-items: flex-start; margin-bottom: 24px; }
.modal-title { margin: 0; color: #f8fafc; font-size: 1.4rem; }
.modal-subtitle { margin: 6px 0 0; color: #94a3b8; }
.icon-button { background: transparent; border: none; color: #94a3b8; font-size: 2rem; line-height: 1; cursor: pointer; }
.icon-button:hover { color: #f8fafc; }
.details-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.detail-card { background: #0f172a; border: 1px solid #334155; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 8px; }
.detail-card.full-width { grid-column: 1 / -1; }
.detail-label { color: #94a3b8; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700; }
.detail-value { color: #f8fafc; font-size: 0.98rem; line-height: 1.5; }
.detail-link { color: #38bdf8; font-weight: 700; text-decoration: none; }
.detail-link:hover { text-decoration: underline; }
.notes-text { color: #cbd5e1; }
.modal-footer { margin-top: 24px; display: flex; justify-content: flex-end; }

@media (max-width: 900px) {
  .header-main { flex-direction: column; }
  .stats-grid { flex-wrap: wrap; }
}

@media (max-width: 768px) {
  .admin-content { margin-left: 0; padding: 24px; }
  .details-grid { grid-template-columns: 1fr; }
}
</style>
