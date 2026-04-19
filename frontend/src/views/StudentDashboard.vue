<script setup>
import { ref, computed, onMounted, watch } from "vue"
import { useRouter } from "vue-router"
import API from "@/services/api"

import { useJobsStore } from "@/stores/jobsStore"
import { useApplicationStore } from "@/stores/applicationStore"
import { useAuthStore } from "@/stores/auth"
import StudentSidebar from "@/views/StudentSidebar.vue"

const router = useRouter()
const auth = useAuthStore()
const jobsStore = useJobsStore()
const appStore = useApplicationStore()

// --- Filters & Toggles ---
const filters = ref({ profile: "", location: "", salary: "" })
const eligibilityOnly = ref(false)

// --- Modal State ---
const showModal = ref(false)
const selectedJob = ref(null)
const isApplying = ref(false)
const isExporting = ref(false)

function formatDateTime(value) {
  if (!value) return "Not scheduled"

  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) return value

  return parsed.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  })
}

/* Load initial data */
onMounted(async () => {
  await jobsStore.fetchJobs()
  await appStore.fetchApplications()
})

/* Switch job API based on eligibility toggle */
watch(eligibilityOnly, async () => {
  if (eligibilityOnly.value) {
    await jobsStore.fetchRecommendedJobs()
  } else {
    await jobsStore.fetchJobs()
  }
})

/* Async CSV Export */
async function handleExport() {
  if (isExporting.value) return

  try {
    isExporting.value = true
    await API.post("/api/applications/export")
    alert("Your CSV export has started. It will be downloaded automatically in a few moments.")
    await waitForAndDownloadExport()
  } catch (err) {
    console.error("Export failed", err)
    alert(err.response?.data?.message || err.message || "CSV export failed.")
  } finally {
    isExporting.value = false
  }
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms))
}

async function downloadExport() {
  const res = await API.get("/api/applications/export/download", { responseType: "blob" })
  const url = window.URL.createObjectURL(new Blob([res.data]))
  const link = document.createElement("a")
  link.href = url
  link.setAttribute("download", "applications_export.csv")
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

async function waitForAndDownloadExport() {
  const maxAttempts = 15

  for (let attempt = 0; attempt < maxAttempts; attempt += 1) {
    try {
      await downloadExport()
      return
    } catch (err) {
      if (err.response?.status !== 404) {
        throw err
      }

      await delay(2000)
    }
  }

  throw new Error("CSV export is still in progress. Please try again in a few seconds.")
}

/* Modal Logic */
function openJobDetails(job) {
  selectedJob.value = job
  showModal.value = true
}

/* Check if user already applied to the selected job */
const hasAppliedToSelectedJob = computed(() => {
  if (!selectedJob.value || !appStore.applications) return false;
  // Make sure 'job_id' matches the key your backend returns in the application history
  return appStore.applications.some(app => app.job_id === selectedJob.value.id);
})

/* Apply logic with error handling and state refresh */
async function confirmApply() {
  if (!selectedJob.value) return
  isApplying.value = true
  
  try {
    await jobsStore.applyToJob(selectedJob.value.id)
    await appStore.fetchApplications() // Refresh history immediately so button updates
    alert("Application submitted successfully!")
    // Keep modal open so they can see the button change to "Already Applied", or close it:
    // showModal.value = false 
  } catch (err) {
    const msg = err.response?.data?.message || "Application failed. Check if you have already applied."
    alert(`Error: ${msg}`)
  } finally {
    isApplying.value = false
  }
}

/* Filter logic */
const filteredJobs = computed(() => {
  if (!jobsStore.jobs) return []
  return jobsStore.jobs.filter(job => {
    if (filters.value.profile && !job.title.toLowerCase().includes(filters.value.profile.toLowerCase())) return false
    if (filters.value.location && !job.location?.toLowerCase().includes(filters.value.location.toLowerCase())) return false
    if (filters.value.salary && (job.package || job.salary) < Number(filters.value.salary)) return false
    return true
  })
})

const upcomingInterviews = computed(() => {
  const now = Date.now()

  return (appStore.applications || [])
    .filter(app => app.interview?.scheduled_at)
    .map(app => ({
      ...app,
      interviewDate: new Date(app.interview.scheduled_at),
    }))
    .filter(app => !Number.isNaN(app.interviewDate.getTime()) && app.interviewDate.getTime() >= now)
    .sort((a, b) => a.interviewDate - b.interviewDate)
})
</script>

<template>
  <div class="admin-layout">
    <StudentSidebar />

    <main class="admin-content">
      <header class="page-header">
        <div class="header-main">
          <div>
            <h1 class="brand-text">Student Dashboard</h1>
            <p class="subtitle">Discover opportunities and track your placement progress.</p>
          </div>
        </div>
      </header>

      <div class="dashboard-content">
        <section class="card-section">
          <div class="section-header">
            <h2>Upcoming Interviews</h2>
            <span class="section-count">{{ upcomingInterviews.length }}</span>
          </div>

          <div v-if="appStore.loading" class="empty-state">Checking your interview schedule...</div>

          <div v-else-if="upcomingInterviews.length" class="history-list">
            <div v-for="app in upcomingInterviews" :key="`interview-${app.application_id}`" class="history-item interview-item">
              <div class="history-main">
                <h3>{{ app.job_title }}</h3>
                <p>{{ app.company || app.company_name }}</p>
                <div class="interview-meta">
                  <span>{{ formatDateTime(app.interview.scheduled_at) }}</span>
                  <span>{{ app.interview.mode || "Online" }}</span>
                </div>
                <a
                  v-if="app.interview.meeting_link"
                  :href="app.interview.meeting_link"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="meeting-link"
                >
                  Join Meeting
                </a>
                <p v-if="app.interview.notes" class="interview-notes">{{ app.interview.notes }}</p>
              </div>
              <span class="status-badge shortlisted">Interview Scheduled</span>
            </div>
          </div>

          <div v-else class="empty-state">
            No upcoming interviews yet.
          </div>
        </section>

        <section class="card-section">
          <div class="section-header">
            <h2>Job Opportunities</h2>
            <div class="header-actions">
              <div class="toggle-wrapper">
                <span class="toggle-label">Eligibility Only</span>
                <label class="switch">
                  <input type="checkbox" v-model="eligibilityOnly">
                  <span class="slider round"></span>
                </label>
              </div>
            </div>
          </div>

          <div class="job-layout">
            <aside class="filter-panel">
              <h3>Filters</h3>
              <input v-model="filters.profile" placeholder="Job Title / Profile" class="filter-input" />
              <input v-model="filters.location" placeholder="Location" class="filter-input" />
              <input v-model="filters.salary" type="number" placeholder="Min Salary (LPA)" class="filter-input" />
            </aside>

            <div class="job-list">
              <div v-if="jobsStore.loading" class="empty-state">
                <div class="spinner"></div> Fetching opportunities...
              </div>
              
              <div v-else-if="filteredJobs.length === 0" class="empty-state">
                No matching jobs found. Adjust your filters or toggle eligibility.
              </div>

              <div v-else v-for="job in filteredJobs" :key="job.id" class="job-card">
                <div class="job-details">
                  <h3>{{ job.title }}</h3>
                  <p class="company-name">{{ job.company || job.company_name }}</p>
                  <div class="meta-info">
                    <span class="tag-blue"><i class="bi bi-geo-alt"></i> {{ job.location || 'Remote' }}</span>
                    <span class="tag-gold"><i class="bi bi-currency-rupee"></i> {{ job.package || job.salary }} LPA</span>
                  </div>
                </div>
                <button class="btn-primary" @click="openJobDetails(job)">View Details</button>
              </div>
            </div>
          </div>
        </section>

        <section class="card-section">
          <div class="section-header">
            <h2>Application History</h2>
            <button class="btn-export" @click="handleExport" :disabled="isExporting">
              <i class="bi bi-download"></i> {{ isExporting ? "Exporting..." : "Export CSV" }}
            </button>
          </div>

          <div v-if="appStore.loading" class="empty-state">Loading your applications...</div>

          <div v-else class="history-list">
            <div v-for="app in appStore.applications" :key="app.application_id" class="history-item">
              <div class="history-main">
                <h3>{{ app.job_title }}</h3>
                <p>{{ app.company || app.company_name }}</p>
                <p v-if="app.interview?.scheduled_at" class="history-subline">
                  Interview: {{ formatDateTime(app.interview.scheduled_at) }}
                </p>
              </div>
              <span class="status-badge" :class="app.status.toLowerCase()">
                {{ app.status }}
              </span>
            </div>
            
            <div v-if="appStore.applications.length === 0" class="empty-state">
              You haven't applied to any jobs yet.
            </div>
          </div>
        </section>
      </div>

      <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
        <div class="modal-content card-section">
          <header class="modal-header">
            <div>
              <h2 class="brand-text">{{ selectedJob.title }}</h2>
              <p class="company-sub">{{ selectedJob.company || selectedJob.company_name }}</p>
            </div>
            <button class="close-btn" @click="showModal = false">&times;</button>
          </header>

          <div class="modal-body">
            <div class="info-grid">
              <div class="info-item">
                <label>Location</label>
                <div class="value">{{ selectedJob.location || 'Not Specified' }}</div>
              </div>
              <div class="info-item">
                <label>Compensation</label>
                <div class="value tag-gold">{{ selectedJob.package || selectedJob.salary }} LPA</div>
              </div>
              <div class="info-item full-width" v-if="selectedJob.min_cgpa">
                <label>Minimum Eligibility</label>
                <div class="value">{{ selectedJob.min_cgpa }} CGPA</div>
              </div>
            </div>

            <div class="description-box">
              <label>Job Description</label>
              <p>{{ selectedJob.description || 'No detailed description provided by the company.' }}</p>
            </div>
          </div>

          <footer class="modal-footer">
            <button class="btn-reject" @click="showModal = false">Cancel</button>
            
            <button 
              v-if="hasAppliedToSelectedJob" 
              class="btn-applied" 
              disabled
            >
              <i class="bi bi-check-circle-fill"></i> Already Applied
            </button>

            <button 
              v-else 
              class="btn-primary" 
              @click="confirmApply" 
              :disabled="isApplying"
            >
              {{ isApplying ? 'Submitting...' : 'Apply Now' }}
            </button>
          </footer>
        </div>
      </div>

    </main>
  </div>
</template>

<style scoped>
/* Core Layout */
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; font-family: 'Inter', sans-serif; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; margin-left: 260px; overflow-y: auto; }

/* Header */
.page-header { margin-bottom: 30px; }
.brand-text { color: #10b981; font-size: 2rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 8px; font-size: 1.1rem; }

/* Sections */
.card-section { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; margin-bottom: 30px; }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; border-bottom: 1px solid #334155; padding-bottom: 15px; }
h2 { font-size: 1.25rem; color: #f1f5f9; margin: 0; }
.section-count { background: rgba(16, 185, 129, 0.12); color: #10b981; padding: 4px 10px; border-radius: 999px; font-size: 0.75rem; font-weight: 700; }

/* Job Grid Layout */
.job-layout { display: grid; grid-template-columns: 240px 1fr; gap: 30px; }

/* Filters */
.filter-panel { display: flex; flex-direction: column; gap: 12px; }
.filter-panel h3 { font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; margin: 0; font-weight: 700; }
.filter-input { padding: 12px; background: #0f172a; border: 1px solid #334155; border-radius: 8px; color: white; font-size: 0.9rem; transition: border-color 0.2s; }
.filter-input:focus { outline: none; border-color: #10b981; }

/* Job List */
.job-list { display: flex; flex-direction: column; gap: 16px; }
.job-card { background: #0f172a; border: 1px solid #334155; padding: 20px; border-radius: 10px; display: flex; justify-content: space-between; align-items: center; transition: all 0.2s ease; }
.job-card:hover { border-color: #38bdf8; transform: translateY(-2px); box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.job-details h3 { margin: 0 0 4px 0; font-size: 1.15rem; color: #f8fafc; }
.company-name { color: #94a3b8; font-size: 0.9rem; margin: 0 0 12px 0; }
.meta-info { display: flex; gap: 12px; }

/* Tags */
.tag-blue { background: rgba(56, 189, 248, 0.1); color: #38bdf8; padding: 4px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: 700; }
.tag-gold { background: rgba(251, 191, 36, 0.1); color: #fbbf24; padding: 4px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: 700; }

/* History Section */
.history-list { display: flex; flex-direction: column; }
.history-item { display: flex; justify-content: space-between; align-items: center; padding: 16px 0; border-bottom: 1px solid #334155; }
.history-item:last-child { border-bottom: none; }
.history-main h3 { margin: 0 0 4px 0; font-size: 1.05rem; }
.history-main p { margin: 0; color: #94a3b8; font-size: 0.85rem; }
.history-subline { margin-top: 8px !important; color: #cbd5e1 !important; }
.interview-item { align-items: flex-start; gap: 20px; }
.interview-meta { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 10px; color: #cbd5e1; font-size: 0.85rem; }
.meeting-link { display: inline-block; margin-top: 10px; color: #38bdf8; text-decoration: none; font-weight: 700; }
.meeting-link:hover { text-decoration: underline; }
.interview-notes { margin-top: 10px !important; color: #cbd5e1 !important; line-height: 1.5; }

.status-badge { padding: 6px 12px; border-radius: 8px; font-size: 0.75rem; font-weight: 800; text-transform: uppercase; }
.status-badge.applied { background: rgba(245, 158, 11, 0.15); color: #fbbf24; }
.status-badge.shortlisted { background: rgba(14, 165, 233, 0.15); color: #38bdf8; }
.status-badge.selected { background: rgba(16, 185, 129, 0.15); color: #10b981; }
.status-badge.rejected { background: rgba(239, 68, 68, 0.15); color: #ef4444; }

/* MODAL STYLES */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.85); backdrop-filter: blur(4px); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { width: 95%; max-width: 600px; padding: 32px; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5); margin-bottom: 0; }
.modal-header { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid #334155; padding-bottom: 16px; margin-bottom: 20px; }
.company-sub { color: #94a3b8; font-size: 1rem; margin-top: 4px; }
.close-btn { background: none; border: none; color: #94a3b8; font-size: 2rem; cursor: pointer; line-height: 1; transition: color 0.2s; }
.close-btn:hover { color: #f8fafc; }

.modal-body { display: flex; flex-direction: column; gap: 24px; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.full-width { grid-column: span 2; }
.info-item label, .description-box label { display: block; color: #64748b; font-size: 0.75rem; text-transform: uppercase; font-weight: 800; margin-bottom: 8px; letter-spacing: 0.05em; }
.info-item .value { font-size: 1.1rem; color: #f8fafc; font-weight: 500; }
.description-box p { color: #cbd5e1; line-height: 1.6; font-size: 0.95rem; background: #0f172a; padding: 16px; border-radius: 8px; border: 1px solid #334155; margin: 0; }

.modal-footer { display: flex; justify-content: flex-end; gap: 12px; border-top: 1px solid #334155; padding-top: 20px; margin-top: 24px; }

/* General Buttons */
button { font-family: inherit; }
.btn-primary { background: #10b981; color: #064e3b; padding: 10px 20px; border: none; border-radius: 8px; font-weight: 700; cursor: pointer; transition: 0.2s; }
.btn-primary:hover:not(:disabled) { background: #059669; transform: translateY(-1px); }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

.btn-reject { background: #334155; color: #f1f5f9; padding: 10px 20px; border: none; border-radius: 8px; font-weight: 600; cursor: pointer; transition: 0.2s; }
.btn-reject:hover { background: #475569; }

/* NEW ALREADY APPLIED BUTTON */
.btn-applied { background: rgba(16, 185, 129, 0.1); color: #10b981; border: 1px solid #10b981; padding: 10px 20px; border-radius: 8px; font-weight: 700; cursor: not-allowed; display: flex; align-items: center; gap: 8px; }

.btn-export { background: transparent; border: 1px solid #38bdf8; color: #38bdf8; padding: 8px 16px; border-radius: 6px; font-weight: 600; cursor: pointer; transition: 0.2s; display: flex; align-items: center; gap: 8px; }
.btn-export:hover { background: rgba(56, 189, 248, 0.1); }
.btn-export:disabled { opacity: 0.6; cursor: wait; }

.empty-state { text-align: center; color: #64748b; padding: 40px; font-style: italic; background: #0f172a; border-radius: 8px; border: 1px dashed #334155; }

/* Toggle Switch Styling */
.toggle-wrapper { display: flex; align-items: center; gap: 12px; }
.toggle-label { font-size: 0.85rem; color: #94a3b8; font-weight: 700; text-transform: uppercase; }
.switch { position: relative; display: inline-block; width: 44px; height: 24px; }
.switch input { opacity: 0; width: 0; height: 0; }
.slider { position: absolute; cursor: pointer; top: 0; left: 0; right: 0; bottom: 0; background-color: #334155; transition: .4s; border: 1px solid #475569; border-radius: 34px; }
.slider:before { position: absolute; content: ""; height: 16px; width: 16px; left: 3px; bottom: 3px; background-color: white; transition: .4s; border-radius: 50%; }
input:checked + .slider { background-color: #10b981; border-color: #059669; }
input:checked + .slider:before { transform: translateX(20px); }
</style>
