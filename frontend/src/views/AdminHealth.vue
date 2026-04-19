<script setup>
import { computed, onMounted, ref } from "vue"
import API from "@/services/api"
import AdminNavbar from "@/views/AdminNavbar.vue"

const checks = ref([])
const loading = ref(false)
const lastCheckedAt = ref("")

function makeStatus(ok) {
  return ok ? "healthy" : "failed"
}

function formatTime(timestamp) {
  if (!timestamp) return "Not checked yet"
  return new Date(timestamp).toLocaleString()
}

const summary = computed(() => {
  const passed = checks.value.filter((item) => item.ok).length
  const total = checks.value.length
  return {
    total,
    passed,
    failed: total - passed,
    label: total > 0 && passed === total ? "All key backend checks passed" : "Some backend checks need attention"
  }
})

async function runHealthChecks() {
  loading.value = true
  try {
    const res = await API.get("/api/admin/system-health")
    checks.value = (res.data?.checks || []).map((check) => ({
      ...check,
      status: makeStatus(Boolean(check.ok)),
      error: check.error || ""
    }))
    lastCheckedAt.value = new Date().toISOString()
  } catch (error) {
    checks.value = [
      {
        key: "system-health-request",
        title: "System Health Endpoint",
        ok: false,
        status: "failed",
        detail: "Unable to load backend system health report.",
        meta: null,
        error:
          error?.response?.data?.error ||
          error?.response?.data?.message ||
          (error?.message === "Network Error"
            ? "Network error. Restart the backend server to load the latest system health route, then try again."
            : error?.message) ||
          "Unknown error"
      }
    ]
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  runHealthChecks()
})
</script>

<template>
  <div class="admin-layout">
    <AdminNavbar />

    <main class="admin-content">
      <header class="page-header">
        <div class="header-main">
          <div>
            <h1 class="brand-text">System Health</h1>
            <p class="subtitle">
              Monitor the key backend services and confirm the admin-facing APIs are responding correctly.
            </p>
          </div>

          <div class="stats-grid">
            <div class="stat-card blue">
              <span class="stat-label">Last Checked</span>
              <span class="stat-value stat-value-text">{{ formatTime(lastCheckedAt) }}</span>
            </div>
            <div class="stat-card green">
              <span class="stat-label">Healthy</span>
              <span class="stat-value">{{ summary.passed }}</span>
            </div>
            <div class="stat-card gold">
              <span class="stat-label">Needs Attention</span>
              <span class="stat-value">{{ summary.failed }}</span>
            </div>
            <div class="stat-card action-card">
              <span class="stat-label">Refresh</span>
              <button class="refresh-btn" @click="runHealthChecks" :disabled="loading">
                {{ loading ? "Refreshing..." : "Run Checks" }}
              </button>
            </div>
          </div>
        </div>
      </header>

      <section class="card-section summary-section">
        <div class="section-header">
          <h2>Health Summary</h2>
        </div>
        <p class="summary-copy" :class="summary.failed === 0 && summary.total > 0 ? 'summary-good' : 'summary-warn'">
          {{ summary.label }}
        </p>
      </section>

      <section class="health-grid">
        <article v-for="check in checks" :key="check.key" class="health-card">
          <div class="card-top">
            <div>
              <h2>{{ check.title }}</h2>
              <p class="card-description">{{ check.description }}</p>
            </div>
            <span :class="check.ok ? 'status-pill healthy' : 'status-pill failed'">
              {{ check.ok ? "Healthy" : "Failed" }}
            </span>
          </div>

          <p class="detail">{{ check.detail }}</p>

          <div v-if="check.meta" class="meta-row">
            <span v-if="check.meta.host">Host: {{ check.meta.host }}</span>
            <span v-if="check.meta.port">Port: {{ check.meta.port }}</span>
            <span v-if="check.meta.useTls">TLS: {{ check.meta.useTls }}</span>
          </div>

          <p v-if="check.error" class="error-text">{{ check.error }}</p>
        </article>
      </section>
    </main>
  </div>
</template>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; overflow-y: auto; }
.page-header { margin-bottom: 30px; }
.header-main { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 20px; }
.brand-text { color: #10b981; font-size: 2.25rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 8px; font-size: 1.05rem; max-width: 680px; line-height: 1.6; }
.stats-grid { display: flex; gap: 16px; flex-wrap: wrap; }
.stat-card { background: #1e293b; padding: 16px 24px; border-radius: 12px; border: 1px solid #334155; min-width: 150px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.stat-label { display: block; color: #94a3b8; font-size: 0.7rem; text-transform: uppercase; font-weight: 700; letter-spacing: 0.05em; margin-bottom: 4px; }
.stat-value { font-size: 1.75rem; font-weight: 800; display: block; }
.stat-value-text { font-size: 1rem; line-height: 1.5; max-width: 220px; }
.stat-card.blue .stat-value { color: #38bdf8; }
.stat-card.green .stat-value { color: #10b981; }
.stat-card.gold .stat-value { color: #fbbf24; }
.action-card { display: flex; flex-direction: column; justify-content: space-between; }
.refresh-btn { border: none; border-radius: 8px; padding: 10px 16px; background: #38bdf8; color: #082f49; font-weight: 800; cursor: pointer; transition: 0.2s; }
.refresh-btn:disabled { opacity: 0.65; cursor: not-allowed; }
.card-section { background: #1e293b; border-radius: 12px; border: 1px solid #334155; padding: 24px; margin-bottom: 24px; }
.summary-section { margin-bottom: 28px; }
.section-header { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
h2 { font-size: 1.25rem; font-weight: 600; color: #f1f5f9; margin: 0; }
.summary-copy { margin: 0; font-size: 1rem; font-weight: 600; }
.summary-good { color: #10b981; }
.summary-warn { color: #fbbf24; }
.health-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 18px; }
.health-card { padding: 24px; border-radius: 12px; background: #1e293b; border: 1px solid #334155; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.card-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; }
.card-description { margin: 8px 0 0; color: #94a3b8; line-height: 1.5; font-size: 0.95rem; }
.status-pill { white-space: nowrap; border-radius: 9999px; padding: 8px 12px; font-size: 0.75rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; }
.status-pill.healthy { background: rgba(16, 185, 129, 0.12); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.35); }
.status-pill.failed { background: rgba(239, 68, 68, 0.12); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); }
.detail { margin: 18px 0 0; color: #e2e8f0; line-height: 1.6; }
.meta-row { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 14px; color: #94a3b8; font-size: 0.92rem; }
.error-text { margin: 14px 0 0; color: #fca5a5; font-size: 0.92rem; line-height: 1.5; }

@media (max-width: 768px) {
  .admin-content { padding: 24px; }
  .brand-text { font-size: 2rem; }
  .stats-grid { width: 100%; }
  .stat-card { width: 100%; }
  .refresh-btn { width: 100%; }
}
</style>
