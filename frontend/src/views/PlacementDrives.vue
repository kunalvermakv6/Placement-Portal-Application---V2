<script setup>
import { ref, onMounted, computed } from "vue"
import { useCompanyJobsStore } from "@/stores/companyJobsStore"
import CompanySidebar from "@/views/CompanySidebar.vue"
import { useAccessStore } from "@/stores/accessControl"

const jobsStore = useCompanyJobsStore()
const access = useAccessStore()
const isNotApproved = computed(() => !access.canPostJobs)

// --- UI State ---
const isModalOpen = ref(false)
const showForm = ref(false)
const errorMessage = ref(null) // Holds the error message to show on screen
const selectedJob = ref(null)
const branchOptions = [
  "Computer Science", 
  "Electrical Engineering", 
  "Mechanical Engineering", 
  "Civil Engineering", 
  "Chemical Engineering", 
  "Aerospace Engineering", 
  "Data Science"
]
const currentYear = new Date().getFullYear()
const yearOptions = Array.from({ length: 5 }, (_, i) => (currentYear + i).toString())


// --- Form State for New Drive ---
const newJob = ref({
  title: "",
  description: "",
  min_cgpa: "",
  eligible_branches: [], // Changed to Array for checkboxes
  min_graduation_years: [],
  location: "",
  package: "",
  deadline: "",
  requirements: ""
})

// Fetch data on load
onMounted(async () => {
  try {
    await access.checkPermissions()
    await jobsStore.fetchCompanyJobs()
    
  } catch (err) {
    errorMessage.value = "Failed to load placement drives. Please refresh the page."
  }
})



// --- Modal Logic ---
function openDetails(job) {
  selectedJob.value = job
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
  selectedJob.value = null
}

// --- Action Handlers ---
async function handleCreate() {
  errorMessage.value = null 
  
  // Validation check for CGPA
  if (parseFloat(newJob.value.min_cgpa) > 10 || parseFloat(newJob.value.min_cgpa) < 0) {
    errorMessage.value = "Min CGPA must be between 0 and 10."
    return
  }

  try {
    // Construct the payload with correct backend keys
    const payload = {
      title: newJob.value.title,
      description: newJob.value.description,
      location: newJob.value.location,
      package: newJob.value.package,
      deadline: newJob.value.deadline,
      requirements: newJob.value.requirements,
      
      // Mapping to the specific keys shown in your API response
      eligibility_cgpa: newJob.value.min_cgpa,
      eligibility_branch: newJob.value.eligible_branches.join(", "),
      eligibility_graduation_year: newJob.value.min_graduation_years.join(", ")
    }

    await jobsStore.createJob(payload)
    
    showForm.value = false
    // Reset form with empty arrays for checkboxes
    newJob.value = { 
      title: "", description: "", min_cgpa: "", eligible_branches: [], 
      min_graduation_years: [], location: "", package: "", deadline: "", requirements: "" 
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.errors?.[0] || "An unexpected error occurred."
  }
}

async function handleClose(jobId) {
  errorMessage.value = null
  if (confirm("Are you sure you want to close this placement drive? This action cannot be undone.")) {
    try {
      await jobsStore.closeJob(jobId)
    } catch (err) {
      errorMessage.value = "Could not close the drive. Please try again later."
    }
  }
}

// --- Computed Filters ---
// Drives waiting for Admin approval
const pendingDrives = computed(() => 
  jobsStore.jobs.filter(j => j.status === 'Pending')
)

// Drives that are Approved and currently open
const approvedDrives = computed(() => 
  jobsStore.jobs.filter(j => j.status === 'Approved')
)

// Drives that are manually closed or expired
const historicalDrives = computed(() => 
  jobsStore.jobs.filter(j => j.status === 'Closed')
)
</script>

<template>
  <div class="company-layout">
    <CompanySidebar />

    <main class="company-content">
      <header class="page-header">
        <div class="header-main">
          <h1 class="brand-text">Placement Drives</h1>
          <div class="button-wrapper">
            <button 
              class="btn-primary" 
              :disabled="isNotApproved || access.loading" 
              :class="{ 'btn-disabled': isNotApproved }"
              @click="showForm = !showForm"
            >
              <span v-if="access.loading">Checking Status...</span>
              <span v-else>{{ showForm ? 'Close Form' : '+ Create New Drive' }}</span>
            </button>
            
            <p v-if="access.isBlacklisted" class="error-hint">
              Your account is restricted (Blacklisted).
            </p>
            
            <p v-else-if="isNotApproved && !access.loading" class="approval-hint">
              Awaiting admin approval...
            </p>
          </div>
        </div>
      </header>

      <transition name="fade">
        <div v-if="errorMessage" class="error-banner">
          <div class="error-message">
            <span class="error-icon">⚠️</span>
            <p>{{ errorMessage }}</p>
          </div>
          <button class="error-close" @click="errorMessage = null">&times;</button>
        </div>
      </transition>

      <transition name="fade">
        <section v-if="showForm" class="card-section form-card">
          <h2>New Placement Drive Details</h2>
          <form @submit.prevent="handleCreate" class="job-form">
            <div class="form-grid">
              <input v-model="newJob.title" placeholder="Job Title" required />
              <input v-model="newJob.location" placeholder="Location" required />
              
              <input v-model.number="newJob.min_cgpa" type="number" step="0.01" min="0" max="10" placeholder="Minimum CGPA (0-10)" required />
              
              <input v-model.number="newJob.package" type="number" placeholder="Package (LPA)" required />
              <input v-model="newJob.deadline" type="date" required class="date-input" />
            </div>

            <div class="checkbox-section">
              <label class="section-label">Eligible Branches</label>
              <div class="checkbox-grid">
                <label v-for="branch in branchOptions" :key="branch" class="check-item">
                  <input type="checkbox" :value="branch" v-model="newJob.eligible_branches" />
                  <span>{{ branch }}</span>
                </label>
              </div>
            </div>

            <div class="checkbox-section">
              <label class="section-label">Eligible Graduation Years</label>
              <div class="checkbox-grid">
                <label v-for="year in yearOptions" :key="year" class="check-item">
                  <input type="checkbox" :value="year" v-model="newJob.min_graduation_years" />
                  <span>{{ year }}</span>
                </label>
              </div>
            </div>
            
            <div class="textarea-group">
              <textarea v-model="newJob.description" placeholder="Job Description (Min. 10 characters)" required></textarea>
              <div class="char-count" :class="{ 'text-danger': newJob.description.length < 10 }">
                Characters: {{ newJob.description.length }} / 10 minimum
              </div>
            </div>

            <textarea v-model="newJob.requirements" placeholder="Additional Requirements (optional)"></textarea>
            
            <div class="form-actions">
              <button type="submit" class="btn-confirm">Post Drive</button>
              <button type="button" class="btn-cancel" @click="showForm = false">Cancel</button>
            </div>
          </form>
        </section>
      </transition>

      <section class="card-section">
        <div class="section-header">
          <h2>Pending Approval</h2>
          <p class="section-subtitle">These drives are waiting for Admin verification.</p>
          <span class="badge yellow">{{ pendingDrives.length }}</span>
        </div>
        <table v-if="pendingDrives.length > 0">
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>Submitted On</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="j in pendingDrives" :key="j.id">
              <td>#{{ j.id }}</td>
              <td>{{ j.title }}</td>
              <td>{{ j.deadline }}</td> <td><span class="status-tag pending">{{ j.status }}</span></td>
              <td>
                <button class="btn-view" @click="openDetails(j)">Preview Details</button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else class="empty-mini">No drives currently pending approval.</div>
      </section>

      <section class="card-section">
        <div class="section-header">
          <h2>Ongoing & Approved Drives</h2>
          <span class="badge emerald">{{ approvedDrives.length }}</span>
        </div>
        <table v-if="approvedDrives.length > 0">
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>Deadline</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="j in approvedDrives" :key="j.id">
              <td>#{{ j.id }}</td>
              <td>{{ j.title }}</td>
              <td>{{ j.deadline }}</td>
              <td><span class="status-tag approved">{{ j.status }}</span></td>
              <td>
                <button class="btn-outline-red" @click="handleClose(j.id)">Close Drive</button>
                <button class="btn-view" @click="openDetails(j)">View Details</button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else class="empty-mini">No active drives found.</div>
      </section>


      <section class="card-section">
        <div class="section-header">
          <h2>Historical Drives</h2>
          <span class="badge slate">{{ historicalDrives.length }}</span>
        </div>
        <table>
          <thead>
            <tr>
              <th>Title</th>
              <th>Location</th>
              <th>Closed Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="j in historicalDrives" :key="j.id">
              <td>{{ j.title }}</td>
              <td>{{ j.location || 'N/A' }}</td>
              <td>{{ j.closed_at || j.deadline || 'N/A' }}</td>
              <td>
                <button class="btn-view" @click="openDetails(j)">View Details</button>
              </td>
            </tr>
          </tbody>
        </table>
      </section>

      <transition name="fade">
        <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
          <div class="modal-card detail-modal">
            <header class="modal-header">
              <div class="header-main">
                <span class="id-badge">#{{ selectedJob.id }}</span>
                <h3>Drive Details: {{ selectedJob.title }}</h3>
              </div>
              <button class="close-btn" @click="closeModal">&times;</button>
            </header>
            
            <div class="modal-body">
              <div class="detail-grid">
                <div class="detail-item">
                  <label>Location</label>
                  <span>{{ selectedJob.location || 'Not Specified' }}</span>
                </div>
                <div class="detail-item">
                  <label>Package</label>
                  <span class="text-emerald">{{ selectedJob.package }} LPA</span>
                </div>
                <div class="detail-item">
                  <label>Min CGPA</label>
                  <span>{{ selectedJob.eligibility_cgpa }}</span>
                </div>
                <div class="detail-item">
                  <label>Grad Year</label>
                  <span>{{ selectedJob.eligibility_graduation_year || 'Not Specified' }}</span>
                </div>
              </div>

              <div class="detail-section">
                <label>Eligible Branches</label>
                <div class="branch-container">
                  <span 
                    v-for="branch in selectedJob.eligibility_branch.split(',')" 
                    :key="branch" 
                    class="branch-tag"
                  >
                    {{ branch.trim() }}
                  </span>
                </div>
              </div>

              <div class="detail-section">
                <label>Job Description</label>
                <div class="content-box">
                  {{ selectedJob.description }}
                </div>
              </div>

              <div v-if="selectedJob.requirements" class="detail-section">
                <label>Additional Requirements</label>
                <div class="content-box">
                  {{ selectedJob.requirements }}
                </div>
              </div>
            </div>

            <footer class="modal-footer">
              <button class="btn-cancel" @click="closeModal">Close</button>
            </footer>
          </div>
        </div>
      </transition>
    </main>
  </div>
</template>

<style scoped>
/* --- Layout & Theme --- */
.company-layout { display: flex; min-height: 100vh; background-color: #0f172a;margin-left: 260px; overflow-y: auto; }
.company-content { flex: 1; padding: 40px; color: #f8fafc; font-family: 'Inter', sans-serif; }
.brand-text { color: #10b981; font-size: 2rem; font-weight: 800; margin: 0; }
.page-header { margin-bottom: 30px; }
.header-main { display: flex; justify-content: space-between; align-items: center; }

/* --- Error Banner Styles --- */
.error-banner {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid #ef4444;
  border-radius: 12px;
  padding: 16px 20px;
  margin-bottom: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #fca5a5;
  backdrop-filter: blur(8px);
  animation: slideDown 0.3s ease-out;
}
.checkbox-section {
  margin-top: 10px;
  background: #0f172a;
  padding: 15px;
  border-radius: 8px;
  border: 1px solid #334155;
}

.section-label {
  display: block;
  font-size: 0.75rem;
  color: #94a3b8;
  font-weight: 800;
  text-transform: uppercase;
  margin-bottom: 12px;
}

.checkbox-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 12px;
}

.check-item {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  font-size: 0.9rem;
  color: #f1f5f9;
}
/* Badge for Pending count */
.badge.yellow {
  background: #78350f;
  color: #fbbf24;
}

/* Subtitle for sections */
.section-subtitle {
  font-size: 0.85rem;
  color: #64748b;
  margin-top: -15px;
  margin-bottom: 15px;
}

/* Empty state styling for sections */
.empty-mini {
  text-align: center;
  padding: 20px;
  color: #475569;
  font-size: 0.9rem;
  border: 1px dashed #334155;
  border-radius: 8px;
  margin-top: 10px;
}

/* Ensure the pending tag is distinct */
.status-tag.pending {
  background: rgba(251, 191, 36, 0.1);
  color: #fbbf24;
  border: 1px solid rgba(251, 191, 36, 0.2);
}

.check-item input[type="checkbox"] {
  width: 18px;
  height: 18px;
  accent-color: #10b981; /* Emerald green theme */
  cursor: pointer;
}

.date-input {
  color-scheme: dark; /* Makes the calendar popup dark mode */
}

.error-message { display: flex; align-items: center; gap: 12px; }
.error-message p { margin: 0; font-weight: 500; font-size: 0.95rem; }
.error-icon { font-size: 1.2rem; }
.error-close {
  background: none;
  border: none;
  color: #ef4444;
  font-size: 1.8rem;
  cursor: pointer;
  line-height: 1;
  padding: 0 5px;
  transition: transform 0.2s;
}
.error-close:hover { transform: scale(1.1); color: #f87171; }

/* --- Form & Character Count --- */
.card-section { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; margin-bottom: 30px; }
.form-card { max-width: 900px; border-top: 4px solid #10b981; }
.job-form { display: flex; flex-direction: column; gap: 20px; }
.form-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }

input, textarea {
  width: 100%;
  padding: 12px 16px;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 8px;
  color: #f8fafc;
  font-size: 0.95rem;
  transition: all 0.2s;
}

input:focus, textarea:focus { outline: none; border-color: #10b981; box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.1); }

.textarea-group { display: flex; flex-direction: column; gap: 8px; }
.char-count { font-size: 0.8rem; color: #94a3b8; text-align: right; font-weight: 500; }
.text-danger { color: #ef4444 !important; font-weight: 700; }

/* --- Tables --- */
table { width: 100%; border-collapse: collapse; margin-top: 10px; }
th { text-align: left; padding: 12px; color: #94a3b8; font-size: 0.8rem; text-transform: uppercase; border-bottom: 1px solid #334155; }
td { padding: 16px 12px; border-bottom: 1px solid #334155; font-size: 0.95rem; }

/* --- Badges & Tags --- */
.badge { font-size: 0.75rem; font-weight: 700; padding: 4px 10px; border-radius: 9999px; }
.badge.emerald { background: #064e3b; color: #34d399; }
.badge.slate { background: #334155; color: #94a3b8; }

.status-tag { font-size: 0.75rem; padding: 4px 8px; border-radius: 4px; font-weight: 600; text-transform: uppercase; }
.status-tag.approved { background: #065f46; color: #34d399; }
.status-tag.pending { background: #451a03; color: #fbbf24; }
.status-tag.closed { background: #1e293b; color: #94a3b8; border: 1px solid #334155; }

/* --- Buttons --- */
button { cursor: pointer; border: none; font-weight: 700; transition: 0.2s; border-radius: 8px; }
.btn-primary { background: #10b981; color: #064e3b; padding: 12px 24px; }
.btn-primary:hover { background: #34d399; transform: translateY(-1px); }
.btn-confirm { background: #10b981; color: #064e3b; padding: 12px 30px; margin-right: 10px; }
.btn-cancel { background: #334155; color: white; padding: 12px 24px; }
.btn-outline-red { background: transparent; border: 1px solid #ef4444; color: #ef4444; padding: 6px 12px; margin-right: 10px; }
.btn-outline-red:hover { background: #ef4444; color: white; }

/* --- Modal Styles --- */
/* --- Modal Header Refinements --- */
.modal-header {
  display: flex;
  justify-content: space-between; /* Pushes title to left and cross to right */
  align-items: center;
  margin-bottom: 20px;
  border-bottom: 1px solid #334155;
  padding-bottom: 15px;
}

.btn-disabled {
  background: #334155 !important; /* Muted slate */
  color: #94a3b8 !important;
  cursor: not-allowed !important;
  transform: none !important;
  opacity: 0.7;
}

.approval-hint {
  font-size: 0.75rem;
  color: #fbbf24; /* Yellow/Amber warning color */
  margin-top: 4px;
  text-align: right;
  font-weight: 600;
}

.close-btn {
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 1.5rem; /* Adjusted for better visibility */
  cursor: pointer;
  padding: 0;
  line-height: 1;
  transition: color 0.2s;
}

.close-btn:hover {
  color: #ef4444; /* Turns red on hover */
}

/* --- Action Button Refinements --- */
.modal-footer {
  margin-top: 25px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  border-top: 1px solid #334155;
  padding-top: 20px;
}

/* Red themed buttons as requested */
.btn-reject, .btn-cancel {
  background: #ef4444 !important; /* Forces red background */
  color: white !important;
  padding: 10px 24px;
  font-weight: 700;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-reject:hover, .btn-cancel:hover {
  opacity: 0.9;
  background: #dc2626 !important; /* Slightly darker red on hover */
}

.btn-view {
  background-color: transparent;
  color: #10b981; /* Emerald Green */
  border: 1px solid #10b981;
  padding: 8px 16px; /* Gives the button proper height and width */
  border-radius: 6px; /* Matches the rounded corners of your other buttons */
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer; /* Shows the clicking hand icon on hover */
  transition: all 0.2s ease; /* Makes the hover effect smooth */
}

.btn-view:hover {
  background-color: rgba(16, 185, 129, 0.1);
  /* Optional: adds a slight glow effect on hover to make it pop */
  box-shadow: 0 0 8px rgba(16, 185, 129, 0.2); 
}
/* If you want Approve to stay green for contrast, keep this: */
.btn-approve {
  background: #10b981;
  color: #064e3b;
  padding: 10px 24px;
  font-weight: 700;
}
.modal-overlay {
  position: fixed; top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(2, 6, 23, 0.8); backdrop-filter: blur(4px);
  display: flex; justify-content: center; align-items: center; z-index: 1000;
}
.modal-card {
  background: #1e293b; border: 1px solid #334155; border-radius: 16px;
  width: 90%; max-width: 650px; padding: 30px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);
}

/* --- Animations --- */
@keyframes slideDown {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}

.fade-enter-active, .fade-leave-active { transition: all 0.3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: scale(0.98); }

/* --- Enhanced Modal Styles --- */
.detail-modal {
  max-width: 700px;
  border: 1px solid #334155;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
  overflow: hidden; /* Keeps content in rounded corners */
}

.modal-header .header-main {
  display: flex;
  align-items: center;
  gap: 12px;
}

.id-badge {
  background: #0f172a;
  color: #94a3b8;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 700;
  border: 1px solid #334155;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  background: #0f172a;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 24px;
}

.detail-item label, .detail-section label {
  display: block;
  color: #64748b;
  font-size: 0.7rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-weight: 800;
  margin-bottom: 6px;
}

.detail-item span {
  color: #f8fafc;
  font-size: 1rem;
  font-weight: 600;
}

.text-emerald {
  color: #10b981 !important;
}

.detail-section {
  margin-bottom: 20px;
}

.branch-tag {
  display: inline-block;
  background: rgba(16, 185, 129, 0.1);
  color: #10b981;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.9rem;
  border: 1px solid rgba(16, 185, 129, 0.2);
  font-weight: 600;
}

.content-box {
  background: #0f172a;
  padding: 16px;
  border-radius: 8px;
  color: #cbd5e1;
  font-size: 0.95rem;
  line-height: 1.6;
  white-space: pre-line; /* Preserves line breaks from backend */
  border: 1px solid #1e293b;
}

.modal-footer {
  background: #1e293b;
  margin: 30px -30px -30px -30px; /* Pulls footer to edges */
  padding: 20px 30px;
  border-top: 1px solid #334155;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

</style>
