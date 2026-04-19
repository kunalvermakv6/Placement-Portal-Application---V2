<script setup>
import { ref, onMounted } from "vue"
import API from "@/services/api"
import { useAuthStore } from "@/stores/auth"
import StudentSidebar from "@/views/StudentSidebar.vue"
import CompanySidebar from "@/views/CompanySidebar.vue"

const auth = useAuthStore()
const loading = ref(true)
const isEditing = ref(false)


// Validation State
const fieldErrors = ref({})
const serverError = ref("")

// Dropdown Options
const branches = ["Computer Science", "Electrical Engineering", "Mechanical Engineering", "Civil Engineering", "Chemical Engineering", "Aerospace Engineering", "Data Science"]
const currentYear = new Date().getFullYear()
const graduationYears = Array.from({ length: 7 }, (_, i) => (currentYear - 2 + i).toString())

const studentProfile = ref({
  full_name: "",
  branch: "",
  cgpa: "",
  graduation_year: "",
  resume_link: "",
  email:""
})

const companyProfile = ref({
  company_name: "",
  website: "",
  hr_contact: "",
  description: "",
  email:""
})

const userEmail = ref("")

async function fetchProfile() {
  try {
    const res = await API.get("/api/profile") 
    const profileData = res.data.profile || res.data.student_profile || res.data.company_profile || res.data
    userEmail.value = profileData.email || "Email hidden"

    if (auth.role === "student") {
      studentProfile.value = { ...studentProfile.value, ...profileData }
    } else if (auth.role === "company") {
      companyProfile.value = { ...companyProfile.value, ...profileData }
    }
  } catch (error) {
    console.error("Failed to load profile:", error)
  } finally {
    loading.value = false
  }
}

// --- VALIDATION FUNCTION ---
function validateForm() {
  fieldErrors.value = {}
  serverError.value = ""
  let isValid = true

  if (auth.role === "student") {
    if (!studentProfile.value.full_name.trim()) { fieldErrors.value.full_name = true; isValid = false; }
    if (!studentProfile.value.branch) { fieldErrors.value.branch = true; isValid = false; }
    
    // CGPA Validation (0-10)
    const cgpaNum = parseFloat(studentProfile.value.cgpa)
    if (isNaN(cgpaNum) || cgpaNum < 0 || cgpaNum > 10) {
      fieldErrors.value.cgpa = true
      serverError.value = "CGPA must be between 0 and 10."
      isValid = false
    }

    if (!studentProfile.value.graduation_year) { fieldErrors.value.graduation_year = true; isValid = false; }
    if (!studentProfile.value.resume_link.startsWith("http")) { fieldErrors.value.resume_link = true; isValid = false; }
  }

  if (auth.role === "company") {
    if (!companyProfile.value.company_name.trim()) { fieldErrors.value.company_name = true; isValid = false; }
    if (!companyProfile.value.website.includes(".")) { fieldErrors.value.website = true; isValid = false; }
  }

  return isValid
}

async function saveProfile() {
  if (!validateForm()) return

  try {
    const payload = auth.role === "student" 
      ? { student_profile: studentProfile.value }
      : { company_profile: companyProfile.value }

    await API.post("/api/profile", payload) 
    isEditing.value = false
    alert("Profile updated successfully!")
  } catch (error) {
    serverError.value = error.response?.data?.error || "Failed to update profile."
  }
}

onMounted(() => {
  fetchProfile()
})
</script>

<template>
  <div class="admin-layout">
    <StudentSidebar v-if="auth.role === 'student'" />
    <CompanySidebar v-else-if="auth.role === 'company'" />

    <main class="admin-content">
      <header class="page-header">
        <div class="header-main">
          <div>
            <h1 class="brand-text">My Profile</h1>
            <p class="subtitle">Manage your personal and account details.</p>
          </div>
          <button v-if="!loading" class="btn-primary" @click="isEditing = !isEditing">
            <i :class="isEditing ? 'bi bi-x-circle' : 'bi bi-pencil-square'"></i>
            {{ isEditing ? 'Cancel Editing' : 'Edit Profile' }}
          </button>
        </div>
      </header>

      <div class="dashboard-content">
        <div v-if="serverError" class="error-banner">
          <i class="bi bi-exclamation-triangle"></i> {{ serverError }}
        </div>

        <div v-if="loading" class="empty-state">Loading profile details...</div>

        <section v-else class="card-section profile-card">
          <div class="section-header">
            <h2>Account Information</h2>
            <span class="badge uppercase">{{ auth.role }} Account</span>
          </div>

          <div class="input-group read-only">
            <label>Account Email (Cannot be changed)</label>
            <div class="fake-input">{{ userEmail }}</div>
          </div>

          <div v-if="auth.role === 'student'" class="form-grid">
            <div class="input-group">
              <label>Full Name</label>
              <input v-model="studentProfile.full_name" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.full_name }" />
            </div>
            
            <div class="input-group">
              <label>Academic Branch</label>
              <select v-model="studentProfile.branch" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.branch }" class="dropdown-style">
                <option v-for="b in branches" :key="b" :value="b">{{ b }}</option>
              </select>
            </div>

            <div class="input-group">
              <label>Current CGPA</label>
              <input v-model.number="studentProfile.cgpa" type="number" step="0.01" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.cgpa }" />
            </div>

            <div class="input-group">
              <label>Graduation Year</label>
              <select v-model="studentProfile.graduation_year" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.graduation_year }" class="dropdown-style">
                <option v-for="y in graduationYears" :key="y" :value="y">{{ y }}</option>
              </select>
            </div>

            <div class="input-group full-width">
              <label>Resume Link</label>
              <input v-model="studentProfile.resume_link" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.resume_link }" />
            </div>
          </div>

          <div v-if="auth.role === 'company'" class="form-grid">
            <div class="input-group">
              <label>Company Name</label>
              <input v-model="companyProfile.company_name" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.company_name }" />
            </div>

            <div class="input-group">
              <label>Company Website</label>
              <input v-model="companyProfile.website" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.website }" />
            </div>

            <div class="input-group">
              <label>HR Contact Person/Phone</label>
              <input v-model="companyProfile.hr_contact" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.hr_contact }" placeholder="e.g. Jane Doe / +91..." />
            </div>

            <div class="input-group">
              <label>Contact Email</label>
              <input v-model="companyProfile.email" :disabled="!isEditing" :class="{ 'input-error': fieldErrors.email }" placeholder="hr@company.com" />
            </div>

            <div class="input-group full-width">
              <label>Company Description</label>
              <textarea 
                v-model="companyProfile.description" 
                :disabled="!isEditing" 
                :class="{ 'input-error': fieldErrors.description }"
                placeholder="Tell students about your company culture, values, and what you look for in candidates..."
              ></textarea>
            </div>
          </div>
          <div class="action-footer" v-if="isEditing">
            <button class="btn-save" @click="saveProfile">
              <i class="bi bi-check2-circle"></i> Save Changes
            </button>
          </div>
        </section>
      </div>
    </main>
  </div>
</template>

<style scoped>
/* Inherited Layout */
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; font-family: 'Inter', sans-serif; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; margin-left: 260px; overflow-y: auto; }

/* Header */
.page-header { margin-bottom: 40px; }
.header-main { display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; }
.brand-text { color: #10b981; font-size: 2.25rem; font-weight: 800; margin: 0; }
.subtitle { color: #94a3b8; font-size: 1.1rem; margin-top: 8px; }

/* Card & Sections */
.profile-card { max-width: 800px; margin: 0 auto; }
.card-section { background: #1e293b; border-radius: 12px; border: 1px solid #334155; padding: 30px; }
.section-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 24px; border-bottom: 1px solid #334155; padding-bottom: 15px; }
h2 { font-size: 1.25rem; font-weight: 600; color: #f1f5f9; margin: 0; }
.badge { background: #334155; color: #f1f5f9; font-size: 0.75rem; font-weight: 700; padding: 4px 10px; border-radius: 6px; }
.uppercase { text-transform: uppercase; letter-spacing: 0.05em; }

/* Form Grid */
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; }
.full-width { grid-column: span 2; }

/* Inputs */
.input-group { display: flex; flex-direction: column; gap: 8px; margin-bottom: 15px; }
label { color: #94a3b8; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }

input, textarea {
  padding: 12px 14px;
  border-radius: 8px;
  border: 1px solid #334155;
  background: #0f172a;
  color: #f8fafc;
  font-size: 0.95rem;
  transition: all 0.2s;
  font-family: inherit;
}

textarea { height: 100px; resize: none; }

/* Disabled vs Active States */
input:disabled, textarea:disabled { opacity: 0.7; cursor: not-allowed; border-color: transparent; background: rgba(15, 23, 42, 0.5); }
input:not(:disabled):focus, textarea:not(:disabled):focus { outline: none; border-color: #10b981; box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.1); }

.fake-input { padding: 12px 14px; border-radius: 8px; background: rgba(15, 23, 42, 0.5); color: #94a3b8; font-size: 0.95rem; }

/* Buttons */
.action-footer { display: flex; justify-content: flex-end; margin-top: 30px; border-top: 1px solid #334155; padding-top: 20px; }

.btn-primary { background: #334155; color: #f8fafc; padding: 10px 20px; border: none; border-radius: 8px; font-weight: 600; cursor: pointer; transition: 0.2s; display: flex; align-items: center; gap: 8px; }
.btn-primary:hover { background: #475569; }

.btn-save { background: #10b981; color: #064e3b; padding: 12px 24px; border: none; border-radius: 8px; font-weight: 700; cursor: pointer; transition: 0.2s; display: flex; align-items: center; gap: 8px; font-size: 1rem; }
.btn-save:hover { background: #059669; transform: translateY(-1px); }

.empty-state { text-align: center; color: #64748b; padding: 40px; font-style: italic; background: #1e293b; border-radius: 12px; border: 1px dashed #334155; max-width: 800px; margin: 0 auto; }
/* Red border for invalid inputs */
.input-error {
  border-color: #ef4444 !important;
  background-color: rgba(239, 68, 68, 0.05) !important;
}

/* Error banner styling */
.error-banner {
  background: rgba(239, 68, 68, 0.15);
  color: #ef4444;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid rgba(239, 68, 68, 0.3);
  margin-bottom: 20px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

/* Styling for select dropdowns to match inputs */
.dropdown-style {
  padding: 12px 14px;
  border-radius: 8px;
  border: 1px solid #334155;
  background: #0f172a;
  color: #f8fafc;
  cursor: pointer;
}

.dropdown-style:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

</style>