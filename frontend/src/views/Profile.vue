<script setup>
import { ref, onMounted, computed } from "vue"
import API from "@/services/api"

// --- State Management ---
const user = ref(null)
const profileData = ref({})
const isEditing = ref(false)
const loading = ref(true)
const errorMessage = ref(null)
const successMessage = ref(null)

// --- Role Detection ---
const userRole = computed(() => {
  if (!user.value) return null;
  if (user.value.roles.includes('admin')) return 'admin';
  if (user.value.roles.includes('company')) return 'company';
  return 'student';
})

// --- Data Fetching ---
async function fetchProfile() {
  loading.value = true
  try {
    // Hits your /api/profile endpoint
    const res = await API.get("/api/profile")
    user.value = res.data.user
    profileData.value = { ...res.data.profile }
  } catch (err) {
    errorMessage.value = "Failed to load profile details."
  } finally {
    loading.value = false
  }
}

// --- Update Logic ---
async function handleUpdate() {
  errorMessage.value = null
  successMessage.value = null
  try {
    // PUT request to update profile
    await API.put("/api/profile", profileData.value)
    successMessage.value = "Profile updated successfully!"
    isEditing.value = false
  } catch (err) {
    errorMessage.value = err.response?.data?.message || "Update failed."
  }
}

onMounted(fetchProfile)
</script>

<template>
  <div class="profile-layout">
    <main class="profile-content">
      <header class="page-header">
        <h1 class="brand-text">My Profile</h1>
        <p class="subtitle">Manage your account information and preferences.</p>
      </header>

      <div v-if="errorMessage" class="error-banner">
        <span>⚠️ {{ errorMessage }}</span>
        <button @click="errorMessage = null">&times;</button>
      </div>
      <div v-if="successMessage" class="success-banner">
        <span>✅ {{ successMessage }}</span>
      </div>

      <div v-if="!loading" class="profile-card">
        <div class="profile-header">
          <div class="user-avatar">
            {{ user.email.charAt(0).toUpperCase() }}
          </div>
          <div class="user-meta">
            <h2>{{ user.email }}</h2>
            <span class="role-badge" :class="userRole">{{ userRole }}</span>
          </div>
          <button @click="isEditing = !isEditing" class="btn-edit">
            {{ isEditing ? 'Cancel Edit' : 'Edit Profile' }}
          </button>
        </div>

        <form @submit.prevent="handleUpdate" class="profile-form">
          <div class="form-grid">
            
            <template v-if="userRole === 'student'">
              <div class="form-group">
                <label>Full Name</label>
                <input v-model="profileData.full_name" :disabled="!isEditing" placeholder="Your Name" required />
              </div>
              <div class="form-group">
                <label>CGPA</label>
                <input v-model="profileData.cgpa" :disabled="!isEditing" type="number" step="0.01" />
              </div>
              <div class="form-group">
                <label>Branch</label>
                <input v-model="profileData.branch" :disabled="!isEditing" />
              </div>
              <div class="form-group">
                <label>Graduation Year</label>
                <input v-model="profileData.graduation_year" :disabled="!isEditing" type="number" />
              </div>
            </template>

            <template v-else-if="userRole === 'company'">
              <div class="form-group">
                <label>Company Name</label>
                <input v-model="profileData.company_name" :disabled="!isEditing" required />
              </div>
              <div class="form-group">
                <label>Website</label>
                <input v-model="profileData.website" :disabled="!isEditing" type="url" />
              </div>
              <div class="form-group full-width">
                <label>Industry</label>
                <input v-model="profileData.industry" :disabled="!isEditing" />
              </div>
              <div class="form-group full-width">
                <label>Company Description</label>
                <textarea v-model="profileData.description" :disabled="!isEditing"></textarea>
              </div>
            </template>

            <template v-else-if="userRole === 'admin'">
              <div class="form-group full-width">
                <label>Admin Full Name</label>
                <input v-model="profileData.full_name" :disabled="!isEditing" />
              </div>
            </template>

          </div>

          <div v-if="isEditing" class="form-actions">
            <button type="submit" class="btn-save">Save Changes</button>
          </div>
        </form>
      </div>

      <div v-else class="loading-state">
        Loading profile data...
      </div>
    </main>
  </div>
</template>
<style scoped>
.profile-layout { display: flex; min-height: 100vh; background-color: #0f172a; }
.profile-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; max-width: 900px; margin: 0 auto; }

.brand-text { color: #10b981; font-size: 2rem; font-weight: 800; margin-bottom: 8px; }
.subtitle { color: #94a3b8; margin-bottom: 40px; }

/* Profile Card */
.profile-card { background: #1e293b; border: 1px solid #334155; border-radius: 16px; padding: 35px; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); }

.profile-header { display: flex; align-items: center; gap: 20px; border-bottom: 1px solid #334155; padding-bottom: 30px; margin-bottom: 30px; }
.user-avatar { width: 80px; height: 80px; background: #10b981; color: #064e3b; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 2rem; font-weight: 800; }
.user-meta h2 { margin: 0; font-size: 1.5rem; }
.role-badge { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 0.75rem; font-weight: 800; text-transform: uppercase; margin-top: 8px; }
.role-badge.admin { background: #ef4444; color: white; }
.role-badge.company { background: #38bdf8; color: #082f49; }
.role-badge.student { background: #10b981; color: #064e3b; }

.btn-edit { margin-left: auto; background: #334155; color: white; border: none; padding: 8px 20px; border-radius: 8px; font-weight: 700; cursor: pointer; }

/* Form Styling */
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 25px; }
.form-group { display: flex; flex-direction: column; gap: 8px; }
.full-width { grid-column: span 2; }

label { font-size: 0.75rem; color: #64748b; text-transform: uppercase; font-weight: 800; letter-spacing: 0.05em; }
input, textarea { background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 12px 16px; color: white; font-size: 1rem; transition: border-color 0.2s; }
input:disabled, textarea:disabled { opacity: 0.6; cursor: not-allowed; border-color: transparent; }
input:focus { outline: none; border-color: #10b981; }

/* Banner Styles */
.error-banner, .success-banner { padding: 15px 20px; border-radius: 8px; margin-bottom: 25px; display: flex; justify-content: space-between; align-items: center; }
.error-banner { background: rgba(239, 68, 68, 0.1); border: 1px solid #ef4444; color: #fca5a5; }
.success-banner { background: rgba(16, 185, 129, 0.1); border: 1px solid #10b981; color: #34d399; }

.form-actions { margin-top: 40px; display: flex; justify-content: flex-end; }
.btn-save { background: #10b981; color: #064e3b; padding: 12px 30px; border: none; border-radius: 8px; font-weight: 800; cursor: pointer; }
</style>