<script setup>
import { ref, computed, onMounted } from 'vue'
import API from "@/services/api"
import CompanySidebar from "@/views/CompanySidebar.vue"

const applications = ref([])
const loading = ref(true)
const processingId = ref(null)
const toast = ref({ show: false, type: "info", message: "" })

const stats = ref({ total: 0, shortlisted: 0, pending: 0, selected: 0 })

const pipelineApplications = computed(() => applications.value.filter(app => app.status !== 'Selected'))
const selectedApplications = computed(() => applications.value.filter(app => app.status === 'Selected'))

const recalculateStats = () => {
  stats.value.total = applications.value.length
  stats.value.shortlisted = applications.value.filter(a => a.status === 'Shortlisted').length
  stats.value.pending = applications.value.filter(a => a.status === 'Applied').length
  stats.value.selected = applications.value.filter(a => a.status === 'Selected').length
}

const fetchApplications = async () => {
  try {
    const res = await API.get('/api/company/all-applications')
    applications.value = res.data
    recalculateStats()
  } finally {
    loading.value = false
  }
}

const showToast = (message, type = 'info') => {
  toast.value = { show: true, type, message }
  setTimeout(() => {
    toast.value.show = false
  }, 4000)
}

const updateStatus = async (appId, newStatus) => {
  processingId.value = appId
  try {
    const res = await API.put(`/api/applications/${appId}`, { status: newStatus })
    const app = applications.value.find(a => a.id === appId)
    if (app) app.status = res?.data?.status || newStatus
    recalculateStats()

    const resolvedStatus = res?.data?.status || newStatus
    const recipient = res?.data?.notification_recipient || 'unknown recipient'

    if (resolvedStatus === 'Shortlisted') {
      const mailSent = Boolean(res?.data?.shortlist_email_sent)
      showToast(
        mailSent
          ? `Student shortlisted and email sent to ${recipient}.`
          : `Student shortlisted, but shortlist email was not sent. ${res?.data?.shortlist_email_error || ''}`.trim(),
        mailSent ? 'success' : 'warn'
      )
    } else if (resolvedStatus === 'Selected') {
      const mailSent = Boolean(res?.data?.selection_email_sent)
      showToast(
        mailSent
          ? `Student selected and email sent to ${recipient}.`
          : `Student selected, but selection email was not sent. ${res?.data?.selection_email_error || ''}`.trim(),
        mailSent ? 'success' : 'warn'
      )
    }
  } finally {
    processingId.value = null
  }
}

const scheduleInterview = async (appId) => {
  const scheduledAt = prompt('Enter interview datetime (YYYY-MM-DDTHH:MM:SS)')
  if (!scheduledAt) return

  const mode = prompt('Interview mode (Online/Offline)', 'Online') || 'Online'
  const meetingLink = mode.toLowerCase() === 'online' ? (prompt('Meeting link (optional)', '') || '') : ''
  const notes = prompt('Notes (optional)', '') || ''

  processingId.value = appId
  try {
    const res = await API.put(`/api/applications/${appId}/interview`, {
      scheduled_at: scheduledAt,
      mode,
      meeting_link: meetingLink,
      notes
    })
    await fetchApplications()
    const mailSent = Boolean(res?.data?.interview_email_sent)
    const recipient = res?.data?.notification_recipient || 'unknown recipient'
    showToast(
      mailSent
        ? `Interview scheduled and email sent to ${recipient}.`
        : `Interview scheduled, but interview email was not sent. ${res?.data?.interview_email_error || ''}`.trim(),
      mailSent ? 'success' : 'warn'
    )
  } finally {
    processingId.value = null
  }
}

onMounted(fetchApplications)
</script>

<template>
  <div class="admin-layout">
    <CompanySidebar />

    <main class="admin-content">
      <div v-if="toast.show" class="toast-banner" :class="toast.type">
        {{ toast.message }}
      </div>

      <header class="page-header">
        <div class="header-main">
          <div class="header-text">
            <h1 class="brand-text">Application Hub</h1>
            <p class="subtitle">Recruitment oversight and candidate management.</p>
          </div>

          <div class="stats-grid">
            <div class="stat-card blue">
              <span class="stat-label">Total Applicants</span>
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
            <div class="stat-card blue">
              <span class="stat-label">Selected</span>
              <span class="stat-value">{{ stats.selected }}</span>
            </div>
          </div>
        </div>
      </header>

      <div class="dashboard-content">
        <section class="card-section">
          <div class="section-header">
            <h2>Candidate Pipeline</h2>
            <span class="badge">{{ pipelineApplications.length }}</span>
          </div>

          <table>
            <thead>
              <tr>
                <th>Student Info</th>
                <th>Target Job</th>
                <th>Status</th>
                <th>Interview</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in pipelineApplications" :key="app.id">
                <td>
                  <div class="student-name">{{ app.student_name }}</div>
                  <div class="student-email">{{ app.student_email }}</div>
                </td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.status }}</td>
                <td>
                  <span v-if="app.interview">{{ app.interview.scheduled_at }}</span>
                  <span v-else>-</span>
                </td>
                <td class="actions">
                  <button
                    v-if="app.status === 'Applied'"
                    class="btn-approve"
                    @click="updateStatus(app.id, 'Shortlisted')"
                    :disabled="processingId === app.id"
                  >
                    Shortlist
                  </button>
                  <button
                    v-if="app.status === 'Shortlisted'"
                    class="btn-view"
                    @click="scheduleInterview(app.id)"
                    :disabled="processingId === app.id"
                  >
                    Schedule
                  </button>
                  <button
                    v-if="app.status === 'Shortlisted'"
                    class="btn-approve"
                    @click="updateStatus(app.id, 'Selected')"
                    :disabled="processingId === app.id"
                  >
                    Select
                  </button>
                  <button
                    class="btn-reject"
                    @click="updateStatus(app.id, 'Rejected')"
                    :disabled="processingId === app.id || app.status === 'Rejected'"
                  >
                    Reject
                  </button>
                </td>
              </tr>
              <tr v-if="!loading && pipelineApplications.length === 0">
                <td colspan="5" class="empty">No applications in pipeline.</td>
              </tr>
            </tbody>
          </table>
        </section>

        <section class="card-section" style="margin-top: 30px;">
          <div class="section-header">
            <h2>Selected Candidates</h2>
            <span class="badge" style="background: #10b981; color: #064e3b;">{{ selectedApplications.length }}</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>Student</th>
                <th>Job</th>
                <th>Status</th>
                <th>Applied At</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in selectedApplications" :key="app.id">
                <td>{{ app.student_name }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.status }}</td>
                <td>{{ app.applied_at }}</td>
              </tr>
              <tr v-if="selectedApplications.length === 0">
                <td colspan="4" class="empty">No candidates selected yet.</td>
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
.admin-content { flex: 1; padding: 40px; color: #f8fafc; margin-left: 260px; overflow-y: auto; }
.page-header { margin-bottom: 40px; }
.header-main { display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; flex-wrap: wrap; }
.brand-text { color: #10b981; font-size: 2.25rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; font-size: 1.1rem; margin-top: 8px; }
.stats-grid { display: flex; gap: 16px; flex-wrap: wrap; }
.stat-card { background: #1e293b; padding: 16px 24px; border-radius: 12px; border: 1px solid #334155; min-width: 140px; }
.stat-label { display: block; color: #94a3b8; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; margin-bottom: 4px; }
.stat-value { font-size: 1.75rem; font-weight: 800; display: block; }
.stat-card.blue .stat-value { color: #38bdf8; }
.stat-card.green .stat-value { color: #10b981; }
.stat-card.gold .stat-value { color: #fbbf24; }
.card-section { background: #1e293b; border-radius: 12px; border: 1px solid #334155; padding: 24px; }
.section-header { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; }
h2 { font-size: 1.25rem; font-weight: 600; color: #f1f5f9; margin: 0; }
.badge { background: #334155; color: #f1f5f9; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 9999px; }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; padding: 12px; color: #94a3b8; font-size: 0.8rem; text-transform: uppercase; border-bottom: 1px solid #334155; }
td { padding: 16px 12px; border-bottom: 1px solid #334155; font-size: 0.95rem; }
.student-name { font-weight: 700; color: #f1f5f9; }
.student-email { font-size: 0.8rem; color: #64748b; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; }
button { padding: 8px 16px; border-radius: 6px; font-size: 0.85rem; font-weight: 600; cursor: pointer; border: none; }
.btn-approve { background: #10b981; color: #064e3b; }
.btn-reject { background: #334155; color: #f1f5f9; }
.btn-view { background: #0ea5e9; color: white; }
button:disabled { opacity: 0.5; cursor: not-allowed; }
.empty { text-align: center; color: #64748b; padding: 40px; font-style: italic; }
.toast-banner { margin-bottom: 16px; border-radius: 8px; padding: 10px 14px; font-weight: 600; border: 1px solid transparent; }
.toast-banner.success { background: rgba(16, 185, 129, 0.14); border-color: rgba(16, 185, 129, 0.4); color: #34d399; }
.toast-banner.warn { background: rgba(245, 158, 11, 0.14); border-color: rgba(245, 158, 11, 0.4); color: #fbbf24; }
</style>
