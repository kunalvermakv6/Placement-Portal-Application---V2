<script setup>
import { ref, onMounted, computed } from "vue"
import API from "@/services/api"
import AdminNavbar from "@/views/AdminNavbar.vue" // Consistency with AdminNavbar.vue

const students = ref([])
const loading = ref(true)
const searchQuery = ref("")

// --- Modal State ---
const isModalOpen = ref(false)
const selectedStudent = ref(null)

// --- Data Fetching ---
// In AdminStudent.vue
async function fetchStudents() {
  loading.value = true
  try {
    // ADDED "/api" BEFORE "/users"
    const res = await API.get("/api/admin/students") 
    
    students.value = res.data.filter(u => u.role === 'student' || u.student_profile)
  } catch (err) {
    console.error("Failed to fetch students", err)
  } finally {
    loading.value = false
  }
}

// --- Blacklist Logic ---
async function toggleBlacklist(userId, currentStatus) {
  const action = currentStatus ? 'Unblock' : 'Blacklist'
  const isConfirmed = confirm(`Are you sure you want to ${action} this student?`)
  if (!isConfirmed) return

  try {
    // Calls the AdminUserBlacklistAPI
    await API.put(`/api/admin/user/${userId}/blacklist`, { 
      is_blacklisted: !currentStatus 
    })
    
    // Update local state instantly
    const student = students.value.find(s => s.id === userId)
    if (student) student.is_blacklisted = !currentStatus
    
    if (isModalOpen.value) closeModal()
  } catch (err) {
    alert("Action failed: " + (err.response?.data?.message || "Server Error"))
  }
}

function openDetails(student) {
  selectedStudent.value = student
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
  selectedStudent.value = null
}

onMounted(fetchStudents)

const filteredStudents = computed(() => {
  return students.value.filter(s => {
    const name = s.student_profile?.full_name || s.email
    return name.toLowerCase().includes(searchQuery.value.toLowerCase())
  })
})
</script>

<template>
  <div class="admin-layout">
    <AdminNavbar />

    <main class="admin-content">
      <header class="page-header">
        <div>
          <h1 class="brand-text">Student Management</h1>
          <p class="subtitle">Monitor student academic progress and portal access.</p>
        </div>
      </header>

      <section class="card-section">
        <div class="section-header">
          <h2>Student Registry</h2>
          <div class="table-controls">
            <input v-model="searchQuery" type="text" placeholder="Search student name..." class="search-input" />
          </div>
        </div>

        <table v-if="!loading" class="admin-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Full Name</th>
              <th>Status</th>
              <th class="text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in filteredStudents" :key="student.id" class="registry-row">
              <td class="id-cell">#{{ student.id }}</td>
              <td>
                <div class="student-info">
                  <span class="name-text">{{ student.student_profile?.full_name || 'N/A' }}</span>
                  <span class="email-subtext">{{ student.email }}</span>
                </div>
              </td>
              <td>
                <span class="status-tag" :class="student.is_blacklisted ? 'rejected' : 'approved'">
                  {{ student.is_blacklisted ? 'Blacklisted' : 'Active' }}
                </span>
              </td>
              <td class="action-cell">
                <button class="btn-view" @click="openDetails(student)">View Profile</button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else class="loading-container">Loading student registry...</div>
      </section>

      <transition name="fade">
        <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
          <div class="modal-card">
            <header class="modal-header">
              <h3 class="brand-text">Profile: {{ selectedStudent.student_profile?.full_name }}</h3>
              <button class="close-btn" @click="closeModal">&times;</button>
            </header>
            
            <div class="modal-body">
              <div class="info-grid">
                <div class="info-item">
                  <label>Email</label>
                  <span>{{ selectedStudent.email }}</span>
                </div>
                <div class="info-item">
                  <label>Branch</label>
                  <span>{{ selectedStudent.student_profile?.branch || 'N/A' }}</span>
                </div>
                <div class="info-item">
                  <label>CGPA</label>
                  <span class="emerald-text">{{ selectedStudent.student_profile?.cgpa || 'N/A' }}</span>
                </div>
                <div class="info-item">
                  <label>Graduation Year</label>
                  <span>{{ selectedStudent.student_profile?.graduation_year || 'N/A' }}</span>
                </div>
              </div>
              <div class="info-section">
                <label>Resume Link</label>
                <div class="content-box">
                  <a v-if="selectedStudent.student_profile?.resume_link" 
                     :href="selectedStudent.student_profile.resume_link" 
                     target="_blank" class="url-text">
                    🔗 View Uploaded Resume
                  </a>
                  <span v-else>No resume link provided.</span>
                </div>
              </div>
            </div>

            <footer class="modal-footer">
              <button 
                :class="selectedStudent.is_blacklisted ? 'btn-unblock' : 'btn-blacklist'" 
                @click="toggleBlacklist(selectedStudent.id, selectedStudent.is_blacklisted)"
              >
                {{ selectedStudent.is_blacklisted ? '🔓 Unblock Student' : '🚫 Blacklist Student' }}
              </button>
              <button class="btn-close-modal" @click="closeModal">Close</button>
            </footer>
          </div>
        </div>
      </transition>
    </main>
  </div>
</template>

<style scoped>
/* REUSE EXACT STYLES FROM AdminCompanies.vue for Similarity */
.admin-layout { display: flex; min-height: 100vh; background-color: #0f172a; }
.admin-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; overflow-y: auto; }
.brand-text { color: #10b981; font-size: 1.8rem; font-weight: 800; letter-spacing: -0.5px; margin: 0; }
.subtitle { color: #94a3b8; margin-top: 4px; font-size: 0.95rem; }

.card-section { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; margin-top: 30px; }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; }
.search-input { background: #0f172a; border: 1px solid #334155; color: white; padding: 10px 16px; border-radius: 8px; width: 320px; outline: none; }
.search-input:focus { border-color: #10b981; }

.admin-table { width: 100%; border-collapse: separate; border-spacing: 0 10px; }
.admin-table th { text-align: left; padding: 0 16px 10px 16px; color: #64748b; font-size: 0.75rem; text-transform: uppercase; font-weight: 800; }
.text-right { text-align: right !important; }
.registry-row td { background: #0f172a; padding: 18px 16px; border-top: 1px solid #334155; border-bottom: 1px solid #334155; vertical-align: middle; }
.registry-row td:first-child { border-radius: 10px 0 0 10px; border-left: 1px solid #334155; color: #64748b; }
.registry-row td:last-child { border-radius: 0 10px 10px 0; border-right: 1px solid #334155; text-align: right; }

.student-info { display: flex; flex-direction: column; gap: 2px; }
.name-text { font-weight: 700; color: #f8fafc; font-size: 1.05rem; }
.email-subtext { font-size: 0.8rem; color: #64748b; }

.status-tag { padding: 5px 12px; border-radius: 6px; font-size: 0.7rem; font-weight: 800; text-transform: uppercase; }
.status-tag.approved { background: rgba(16, 185, 129, 0.1); color: #10b981; }
.status-tag.rejected { background: rgba(239, 68, 68, 0.1); color: #ef4444; }

.modal-overlay { position: fixed; inset: 0; background: rgba(2, 6, 23, 0.85); backdrop-filter: blur(8px); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal-card { background: #1e293b; width: 90%; max-width: 650px; padding: 35px; border-radius: 16px; border: 1px solid #334155; }
.modal-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 15px; margin-bottom: 25px; }
.close-btn { background: none; border: none; color: #94a3b8; font-size: 2rem; cursor: pointer; }

.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; background: #0f172a; padding: 20px; border-radius: 12px; margin-bottom: 25px; }
.info-item label, .info-section label { display: block; font-size: 0.65rem; color: #64748b; text-transform: uppercase; font-weight: 800; margin-bottom: 6px; }
.emerald-text { color: #10b981 !important; font-weight: 800 !important; }
.content-box { background: #0f172a; padding: 18px; border-radius: 10px; color: #cbd5e1; border: 1px solid #1e293b; }
.url-text { color: #38bdf8; text-decoration: none; font-weight: 700; }

.modal-footer { display: flex; justify-content: flex-end; gap: 12px; border-top: 1px solid #334155; padding-top: 25px; margin-top: 25px; }
.btn-view { background: transparent; border: 1px solid #10b981; color: #10b981; padding: 8px 16px; }
.btn-unblock { background: #10b981; color: #064e3b; padding: 10px 24px; }
.btn-blacklist { background: #ef4444; color: white; padding: 10px 24px; }
.btn-close-modal { background: #334155; color: white; padding: 10px 24px; }

.fade-enter-active, .fade-leave-active { transition: opacity 0.2s, transform 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: scale(0.98); }
.loading-container { text-align: center; color: #64748b; padding: 40px; }
</style>