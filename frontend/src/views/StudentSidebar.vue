<script setup>
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from "@/stores/auth"

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const logout = () => {
  auth.logout() // Ensure this clears localStorage and Pinia state
  router.push('/login')
}
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <h1 class="brand-name">Placement<span>Hub</span></h1>
      <span class="role-badge">STUDENT</span>
    </div>

    <nav class="sidebar-nav">
      <router-link to="/student-dashboard" class="nav-item" :class="{ active: route.path === '/student-dashboard' }">
        <i class="bi bi-grid-1x2-fill"></i>
        <span>Dashboard</span>
      </router-link>

      <router-link to="/profile" class="nav-item" :class="{ active: route.path === '/profile' }">
        <i class="bi bi-person-badge-fill"></i>
        <span>My Profile</span>
      </router-link>

      <router-link to="/student/applications" class="nav-item" :class="{ active: route.path === '/student/applications' }">
        <i class="bi bi-file-earmark-text-fill"></i>
        <span>My Applications</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <button @click="logout" class="btn-logout">
        <i class="bi bi-box-arrow-left"></i>
        <span>Logout</span>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  height: 100vh;
  background-color: #0f172a; /* Same deep navy as Admin */
  border-right: 1px solid #1e293b;
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
}

.sidebar-brand {
  padding: 2.5rem 1.5rem;
  text-align: left;
}

.brand-name {
  color: #10b981; /* Emerald Green */
  font-size: 1.5rem;
  font-weight: 800;
  margin: 0;
}

.brand-name span {
  color: #f8fafc;
}

.role-badge {
  display: inline-block;
  font-size: 0.65rem;
  font-weight: 700;
  color: #94a3b8;
  background: #1e293b;
  padding: 2px 8px;
  border-radius: 4px;
  margin-top: 5px;
  letter-spacing: 0.05em;
}

.sidebar-nav {
  flex: 1;
  padding: 0 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.875rem 1rem;
  color: #94a3b8;
  text-decoration: none;
  border-radius: 8px;
  transition: all 0.2s ease;
  font-weight: 500;
}

.nav-item i {
  font-size: 1.2rem;
}

.nav-item:hover {
  background-color: #1e293b;
  color: #f8fafc;
}

.nav-item.active {
  background-color: rgba(16, 185, 129, 0.1);
  color: #10b981;
}

.sidebar-footer {
  padding: 1.5rem;
  border-top: 1px solid #1e293b;
}

.btn-logout {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background-color: #ef4444; /* Red button from your theme */
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-logout:hover {
  background-color: #dc2626;
}
</style>