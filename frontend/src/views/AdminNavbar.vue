<script setup>
import { useRouter } from "vue-router"
import { useAuthStore } from "@/stores/auth"

const router = useRouter()
const auth = useAuthStore()

function logout() {
  if (!confirm("Are you sure you want to logout of the Admin Control Center?")) {
    return
  }
  auth.logout()
  router.replace("/login")
}
</script>

<template>
  <aside class="admin-sidebar">
    <div class="sidebar-top">
      <div class="brand">
        <span class="brand-text">Placement Hub</span>
        <span class="admin-tag">ADMIN</span>
      </div>

      <nav class="sidebar-links">
        <router-link to="/admin-dashboard" class="sidebar-item">Dashboard</router-link>
        <router-link to="/admin/jobs" class="sidebar-item">Placement Drives</router-link>
        <router-link to="/admin/companies" class="sidebar-item">Company Management</router-link>
        <router-link to="/admin/students" class="sidebar-item">Students</router-link>
        <router-link to="/admin/applications" class="sidebar-item">Applications</router-link>
        <router-link to="/admin/health" class="sidebar-item">System Health</router-link>
      </nav>
    </div>

    <div class="sidebar-bottom">
      <button class="logout-btn" @click="logout">Logout</button>
    </div>
  </aside>
</template>

<style scoped>
.admin-sidebar { width: 260px; height: 100vh; background: #020617; border-right: 1px solid #1e293b; display: flex; flex-direction: column; justify-content: space-between; padding: 30px 20px; position: sticky; top: 0; z-index: 100; }
.brand { display: flex; flex-direction: column; gap: 8px; margin-bottom: 40px; }
.brand-text { color: #10b981; font-weight: 800; font-size: 1.5rem; letter-spacing: -0.5px; }
.admin-tag { background: #1e293b; color: #94a3b8; font-size: 0.65rem; padding: 2px 8px; border-radius: 4px; font-weight: 700; width: fit-content; letter-spacing: 1px; }
.sidebar-links { display: flex; flex-direction: column; gap: 10px; }
.sidebar-item { color: #94a3b8; text-decoration: none; font-weight: 600; padding: 12px 16px; border-radius: 8px; transition: all 0.2s ease; display: block; }
.sidebar-item:hover, .router-link-active { background: #1e293b; color: #f8fafc; }
.router-link-active { border-left: 3px solid #10b981; border-radius: 4px 8px 8px 4px; }
.logout-btn { background: #ef4444; color: white; border: none; width: 100%; padding: 12px; border-radius: 8px; font-weight: 700; cursor: pointer; transition: background 0.2s; }
.logout-btn:hover { background: #dc2626; }
</style>
