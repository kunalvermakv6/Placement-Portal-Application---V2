<script setup>
import { ref, computed, onMounted } from "vue"
import API from "@/services/api"
import AdminNavbar from "@/views/AdminNavbar.vue"

const applications = ref([])
const loading = ref(true)
const search = ref("")
const statusFilter = ref("All")

const filteredApplications = computed(() => {
  return applications.value.filter((app) => {
    const q = search.value.trim().toLowerCase()
    const matchSearch =
      !q ||
      app.student_name?.toLowerCase().includes(q) ||
      app.company_name?.toLowerCase().includes(q) ||
      app.job_title?.toLowerCase().includes(q)
    const matchStatus = statusFilter.value === "All" || app.status === statusFilter.value
    return matchSearch && matchStatus
  })
})

async function loadApplications() {
  loading.value = true
  try {
    const res = await API.get("/api/admin/all-applications")
    applications.value = res.data || []
  } finally {
    loading.value = false
  }
}

onMounted(loadApplications)
</script>

<template>
  <div class="admin-layout">
    <AdminNavbar />
    <main class="admin-content">
      <header class="page-header">
        <h1 class="brand-text">All Applications</h1>
        <p class="subtitle">Institute-wide application tracking</p>
      </header>

      <section class="card-section">
        <div class="toolbar">
          <input v-model="search" class="search" placeholder="Search student/company/job..." />
          <select v-model="statusFilter" class="select">
            <option>All</option>
            <option>Applied</option>
            <option>Shortlisted</option>
            <option>Selected</option>
            <option>Rejected</option>
          </select>
        </div>

        <table v-if="!loading && filteredApplications.length">
          <thead>
            <tr>
              <th>ID</th>
              <th>Student</th>
              <th>Company</th>
              <th>Job</th>
              <th>Status</th>
              <th>Interview</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in filteredApplications" :key="app.id">
              <td>#{{ app.id }}</td>
              <td>{{ app.student_name }}</td>
              <td>{{ app.company_name }}</td>
              <td>{{ app.job_title }}</td>
              <td>{{ app.status }}</td>
              <td>{{ app.interview?.scheduled_at || "-" }}</td>
            </tr>
          </tbody>
        </table>
        <div v-else class="empty">
          {{ loading ? "Loading applications..." : "No applications found." }}
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; background: #0f172a; }
.admin-content { flex: 1; padding: 32px; color: #f8fafc; }
.brand-text { color: #10b981; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 8px; }
.card-section { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; margin-top: 24px; }
.toolbar { display: flex; gap: 12px; margin-bottom: 16px; }
.search, .select { background: #0f172a; border: 1px solid #334155; color: #f8fafc; border-radius: 8px; padding: 10px; }
.search { flex: 1; }
table { width: 100%; border-collapse: collapse; }
th, td { border-bottom: 1px solid #334155; padding: 10px; text-align: left; }
th { color: #94a3b8; font-size: 0.8rem; text-transform: uppercase; }
.empty { color: #94a3b8; padding: 20px; text-align: center; }
</style>
