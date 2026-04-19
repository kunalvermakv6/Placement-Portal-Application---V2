<script setup>
import { ref, computed } from "vue"
import API from "@/services/api"
import { useRouter } from "vue-router"
import { useAuthStore } from "@/stores/auth"

const router = useRouter()
const auth = useAuthStore()

const branches = ["Computer Science", "Electrical Engineering", "Mechanical Engineering", "Civil Engineering", "Chemical Engineering", "Aerospace Engineering", "Data Science"]
const currentYear = new Date().getFullYear()
const graduationYears = Array.from({ length: 7 }, (_, i) => (currentYear - 2 + i).toString())

const studentProfile = ref({
  full_name: "",
  branch: "",
  cgpa: "",
  graduation_year: "",
  resume_link: ""
})

const companyProfile = ref({
  company_name: "",
  website: "",
  hr_contact: "",
  description: ""
})

// Track specific field errors
const fieldErrors = ref({})
const serverError = ref("")

// Frontend validation logic
function validateForm() {
  fieldErrors.value = {}
  let valid = true

  if (auth.role === 'student') {
    if (!studentProfile.value.full_name.trim()) { fieldErrors.value.full_name = true; valid = false; }
    if (!studentProfile.value.branch) { fieldErrors.value.branch = true; valid = false; }
    if (!studentProfile.value.graduation_year) { fieldErrors.value.graduation_year = true; valid = false; }
    if (!studentProfile.value.resume_link.includes("http")) { fieldErrors.value.resume_link = true; valid = false; }
    
    // Strict CGPA check
    const cgpaVal = parseFloat(studentProfile.value.cgpa)
    if (isNaN(cgpaVal) || cgpaVal < 0 || cgpaVal > 10) {
      fieldErrors.value.cgpa = true
      serverError.value = "CGPA must be between 0 and 10."
      valid = false
    }
  }
  return valid
}

async function completeProfile() {
  serverError.value = ""
  
  if (!validateForm()) return

  try {
    const role = auth.role
    const payload = role === "student" 
      ? { student_profile: studentProfile.value } 
      : { company_profile: companyProfile.value }

    await API.post("/api/profile", payload)
    auth.setProfileCompleted()
    router.push(role === "student" ? "/student-dashboard" : "/company-dashboard")
  } catch (error) {
    if (error.response?.data?.error) {
      serverError.value = error.response.data.error
    } else {
      serverError.value = "An unexpected error occurred. Please check your connection."
    }
  }
}
</script>

<template>
<div class="profile-wrapper">
  <div class="profile-card">
    <h2>Profile</h2>
    
    <p v-if="serverError" class="error-banner">{{ serverError }}</p>

    <template v-if="auth.role === 'student'">
      <input v-model="studentProfile.full_name" :class="{ 'input-error': fieldErrors.full_name }" placeholder="Full name" />
      
      <select v-model="studentProfile.branch" :class="{ 'input-error': fieldErrors.branch }" class="dropdown">
        <option value="" disabled selected>Select Branch</option>
        <option v-for="branch in branches" :key="branch" :value="branch">{{ branch }}</option>
      </select>

      <input 
        v-model.number="studentProfile.cgpa" 
        type="number" 
        step="0.01" 
        min="0" 
        max="10" 
        :class="{ 'input-error': fieldErrors.cgpa }"
        placeholder="CGPA (Max 10.0)" 
      />

      <select v-model="studentProfile.graduation_year" :class="{ 'input-error': fieldErrors.graduation_year }" class="dropdown">
        <option value="" disabled selected>Select Graduation Year</option>
        <option v-for="year in graduationYears" :key="year" :value="year">{{ year }}</option>
      </select>

      <input v-model="studentProfile.resume_link" :class="{ 'input-error': fieldErrors.resume_link }" placeholder="Resume link (URL)" />
    </template>

    <template v-if="auth.role === 'company'">
      <input v-model="companyProfile.company_name" :class="{ 'input-error': fieldErrors.company_name }" placeholder="Company Name" />
      <input v-model="companyProfile.website" :class="{ 'input-error': fieldErrors.website }" placeholder="Website URL" />
      <input v-model="companyProfile.hr_contact" :class="{ 'input-error': fieldErrors.hr_contact }" placeholder="HR Contact Email" />
      <textarea v-model="companyProfile.description" :class="{ 'input-error': fieldErrors.description }" placeholder="Brief Description"></textarea>
    </template>

    <button @click="completeProfile">Update Profile</button>
  </div>
</div>
</template>

<style scoped>
.profile-wrapper {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #0f172a;
  font-family: 'Inter', sans-serif;
}

.profile-card {
  width: 480px;
  padding: 40px;
  background: #1e293b;
  border-radius: 16px;
  border: 1px solid #334155;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3);
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.profile-card h2 {
  text-align: center;
  margin-bottom: 5px;
  color: #10b981;
  font-size: 1.75rem;
  font-weight: 800;
  letter-spacing: -0.025em;
}

.profile-card h2::after {
  content: "Complete your professional profile";
  display: block;
  font-size: 0.875rem;
  color: #94a3b8;
  font-weight: 400;
  margin-top: 8px;
  letter-spacing: normal;
}

.profile-card input, 
.profile-card textarea {
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid #334155;
  background: #0f172a;
  color: #f8fafc;
  font-size: 0.95rem;
  transition: all 0.2s ease;
}

.profile-card textarea {
  resize: none;
  height: 110px;
  line-height: 1.5;
}
.profile-card .dropdown {
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid #334155;
  background: #0f172a; 
  color: #f8fafc;
  font-size: 0.95rem;
  transition: all 0.2s ease;
  width: 100%;
  appearance: none;
  cursor: pointer;
}

.dropdown {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 1rem center;
  background-size: 1em;
}

.profile-card .dropdown:focus {
  outline: none;
  border-color: #10b981;
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.2);
}

.error-text {
  color: #ef4444;
  font-size: 0.8rem;
  text-align: center;
}

.btn-disabled {
  opacity: 0.5;
  cursor: not-allowed;
  filter: grayscale(1);
}

.profile-card input:focus, 
.profile-card textarea:focus {
  outline: none;
  border-color: #10b981;
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.2);
}

.profile-card input::placeholder, 
.profile-card textarea::placeholder {
  color: #64748b;
}

.profile-card button {
  margin-top: 10px;
  padding: 14px;
  border: none;
  border-radius: 8px;
  background: #10b981;
  color: #064e3b;
  font-weight: 700;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.profile-card button:hover {
  background: #059669;
  transform: translateY(-1px);
}

.profile-card button:active {
  transform: translateY(0px);
}
.input-error {
  border-color: #ef4444 !important;
  background-color: rgba(239, 68, 68, 0.05) !important;
}

.error-banner {
  color: #f8fafc;
  background: #ef4444;
  padding: 10px;
  border-radius: 8px;
  font-size: 0.85rem;
  text-align: center;
  font-weight: 600;
  margin-bottom: 10px;
}

.profile-card button {
  background: #10b981;
  transition: transform 0.2s, background 0.2s;
}

.profile-card button:hover {
  background: #059669;
}
</style>
