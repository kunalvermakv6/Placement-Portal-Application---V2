<script setup>
import { useRouter } from "vue-router"
import { useAuthStore } from "@/stores/auth"

const router = useRouter()
const auth = useAuthStore()

function logout() {
  auth.logout() // Clears Pinia and LocalStorage
  router.replace("/login")
}
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-top">
      <h2 class="logo">PPA <span class="role-tag">COMPANY</span></h2>
      <nav class="nav-links">
        <router-link to="/company-dashboard" class="nav-item">
          Dashboard
        </router-link>
        <router-link to="/company/jobs" class="nav-item">
          Placement Drives
        </router-link>
        <router-link to="/company/applications" class="nav-item">
          Applications
        </router-link>
        <router-link to="/profile" class="nav-item">
          Profile
        </router-link>
        </nav>
    </div>

    <button class="logout-btn" @click="logout">
      Logout
    </button>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  height: 100vh; /* Changed from min-height */
  position: fixed; /* Locks the sidebar in place */
  top: 0;
  left: 0;
  z-index: 100; /* Ensures it stays above other content */
  background: #020617; 
  padding: 30px 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  border-right: 1px solid #1e293b;
}

.logo {
  color: #10b981; /* Emerald green */
  font-size: 1.5rem;
  font-weight: 800;
  margin-bottom: 40px;
}

.role-tag {
  font-size: 0.65rem;
  background: #1e293b;
  color: #94a3b8;
  padding: 2px 6px;
  border-radius: 4px;
  vertical-align: middle;
}

.nav-links {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.nav-item {
  color: #94a3b8;
  text-decoration: none;
  padding: 12px 16px;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.2s;
}

.nav-item:hover, .router-link-active {
  background: #1e293b;
  color: #f8fafc;
}

.logout-btn {
  padding: 12px;
  border: none;
  border-radius: 8px;
  background: #ef4444;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s;
}

.logout-btn:hover { opacity: 0.9; }
</style>