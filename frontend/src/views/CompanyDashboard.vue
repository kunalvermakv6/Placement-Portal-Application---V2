<script setup>
import { ref, onMounted, computed } from "vue"
import API from "@/services/api"
import CompanySidebar from "@/views/CompanySidebar.vue"
import { useAuthStore } from "@/stores/auth" // 1. Import the store

const auth = useAuthStore() // 2. Initialize the store

const stats = ref({
  jobs_posted: 0,
  applications_received: 0,
  students_selected: 0
})

const jobs = ref([])
const loading = ref(true)

async function fetchDashboardData() {
  try {
    const statsRes = await API.get("/api/company/dashboard")
    stats.value = statsRes.data

    const jobsRes = await API.get("/api/company/jobs")
    jobs.value = jobsRes.data
  } catch (error) {
    console.error("Failed to load dashboard data:", error)
  } finally {
    loading.value = false
  }
}

const ongoingDrives = computed(() => 
  jobs.value.filter(j => j.status !== 'Closed')
)

onMounted(async () => {
  // 3. Refresh status from backend before showing data
  await auth.refreshUserStatus() 
  
  // 4. Only proceed if the user hasn't been redirected to /blacklisted
  if (!auth.isBlocked) {
    fetchDashboardData()
  }
})
</script>

<template>
  <div class="company-layout">
    <CompanySidebar />

    <main class="company-content">
      <header class="page-header">
        <h1 class="brand-text">Company Overview</h1>
        <p class="subtitle">Quickly track your recruitment metrics and active drives.</p>
      </header>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon icon-blue">💼</div>
          <div class="stat-info">
            <h3>Jobs Posted</h3>
            <p>{{ stats.jobs_posted }}</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon icon-green">📝</div>
          <div class="stat-info">
            <h3>Total Applications</h3>
            <p>{{ stats.applications_received }}</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon icon-emerald">🏆</div>
          <div class="stat-info">
            <h3>Final Selections</h3>
            <p>{{ stats.students_selected }}</p>
          </div>
        </div>
      </div>

      <section class="ongoing-section">
        <div class="section-header">
          <h2>Active Placement Drives</h2>
          <span v-if="ongoingDrives.length > 0" class="badge emerald">{{ ongoingDrives.length }}</span>
        </div>

        <div v-if="ongoingDrives.length > 0" class="drives-list">
          <div v-for="j in ongoingDrives" :key="j.id" class="drive-mini-card">
            <div class="drive-main">
              <h4>{{ j.title }}</h4>
              <p class="deadline">Deadline: {{ j.deadline }}</p>
            </div>
            <div class="drive-status">
              <span class="status-tag" :class="j.status.toLowerCase()">{{ j.status }}</span>
              <router-link to="/company/jobs" class="view-link">Manage →</router-link>
            </div>
          </div>
        </div>

        <div v-else class="empty-drives">
          <p>No active drives currently. <router-link to="/company/jobs">Create one now</router-link>.</p>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
/* Standard Layout */
.company-layout { display: flex; min-height: 100vh; background-color: #0f172a;margin-left: 260px; overflow-y: auto; }
.company-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; }
.brand-text { color: #10b981; font-size: 2.25rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 8px; font-size: 1.1rem; }

/* Stats Grid */
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 24px; margin-bottom: 50px; }
.stat-card { background: #1e293b; border: 1px solid #334155; border-radius: 16px; padding: 24px; display: flex; align-items: center; gap: 20px; transition: 0.2s; }
.stat-card:hover { transform: translateY(-4px); border-color: #10b981; }
.stat-icon { font-size: 2rem; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; border-radius: 12px; background: #0f172a; }
.stat-info h3 { font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; margin: 0; }
.stat-info p { font-size: 1.85rem; font-weight: 700; color: #f1f5f9; margin: 4px 0 0 0; }

/* Ongoing Section */
.section-header { display: flex; align-items: center; gap: 12px; margin-bottom: 24px; }
.section-header h2 { font-size: 1.25rem; color: #f1f5f9; margin: 0; }
.badge { font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 9999px; background: #10b981; color: #064e3b; }

.drives-list { display: flex; flex-direction: column; gap: 16px; }
.drive-mini-card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; display: flex; justify-content: space-between; align-items: center; transition: 0.2s; }
.drive-mini-card:hover { border-color: #10b981; }

.drive-main h4 { margin: 0; font-size: 1.1rem; color: #f8fafc; }
.deadline { font-size: 0.85rem; color: #94a3b8; margin-top: 4px; }

.drive-status { display: flex; align-items: center; gap: 20px; }
.status-tag { font-size: 0.75rem; padding: 4px 8px; border-radius: 4px; font-weight: 600; text-transform: uppercase; }
.status-tag.approved { background: #065f46; color: #34d399; }
.status-tag.pending { background: #451a03; color: #fbbf24; }

.view-link { color: #10b981; text-decoration: none; font-size: 0.9rem; font-weight: 600; }
.empty-drives { text-align: center; color: #94a3b8; padding: 40px; background: #1e293b; border-radius: 16px; border: 1px dashed #334155; }
.empty-drives a { color: #10b981; text-decoration: none; font-weight: 600; }
</style>