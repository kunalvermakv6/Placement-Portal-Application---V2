import { createRouter, createWebHistory } from "vue-router"
import Landing from "@/views/Landing.vue"
import Login from "@/views/Login.vue"
import Signup from "@/views/Signup.vue"
import Profile from "@/views/MyProfilePage.vue"
import ProfileSetup from "@/views/ProfileSetup.vue"
import StudentDashboard from "@/views/StudentDashboard.vue"
import CompanyDashboard from "@/views/CompanyDashboard.vue"
import AdminDashboard from "@/views/AdminDashboard.vue"
import AdminDrives from "@/views/AdminDrives.vue"
import AdminHealth from "@/views/AdminHealth.vue"

import { useAuthStore } from "@/stores/auth"

const routes = [
  { path: "/", name: "Landing", component: Landing },
  { path: "/login", name: "Login", component: Login },
  { path: "/signup", name: "Signup", component: Signup },
  { 
    path: '/blacklisted', 
    name: "Blacklisted", 
    component: () => import('@/views/Blacklisted.vue') 
  },
  { 
    path: "/profile", 
    name: "Profile", 
    component: Profile, 
    meta: { requiresAuth: true } 
  },
  { 
    path: "/student-dashboard", 
    name: "StudentDashboard", 
    component: StudentDashboard, 
    meta: { requiresAuth: true, role: 'student' } 
  },
  { 
    path: "/company-dashboard", 
    name: "CompanyDashboard", 
    component: CompanyDashboard, 
    meta: { requiresAuth: true, role: 'company' } 
  },
  { 
    path: "/admin-dashboard", 
    name: "AdminDashboard", 
    component: AdminDashboard, 
    meta: { requiresAuth: true, role: 'admin' } 
  },
  {
    path: "/admin/health",
    name: "AdminHealth",
    component: AdminHealth,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: "/company/jobs",
    name: "PlacementDrives",
    component: () => import("@/views/PlacementDrives.vue"),
    meta: { requiresAuth: true, role: 'company' } 
  },
  { 
    path: "/admin/jobs", 
    name: "AdminDrives",
    component: AdminDrives,
    meta: { requiresAuth: true, role: 'admin' } 
  },
  {
    path: "/admin/companies",
    name: "AdminCompanies",
    component: () => import("@/views/AdminCompanies.vue"),
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: "/admin/applications",
    name: "AdminApplications",
    component: () => import("@/views/AdminApplications.vue"),
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: "/company/applications",
    name: "CompanyApplications",
    component: () => import("@/views/CompanyApplication.vue"),
    meta: { requiresAuth: true, role: 'company' }
  },
  {
    path: "/Setup",
    name: "ProfileSetup",
    component: ProfileSetup,
    meta: { requiresAuth: true }
  },
  {
    path: "/student/applications",
    name: "StudentApplications",
    component: () => import("@/views/StudentApplications.vue"),
    meta: { requiresAuth: true, role: 'student' }
  },
  { 
    path: "/admin/students", 
    name: "AdminStudents", 
    component: () => import("@/views/AdminStudent.vue"),
    meta: { requiresAuth: true, role: 'admin' } 
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from) => {
  const auth = useAuthStore()

  // 1. Unified Auth Data
  const token = auth.token || localStorage.getItem("auth_token")
  const role = auth.role || localStorage.getItem("role")
  const isProfileDone = auth.profileCompleted || localStorage.getItem("profile_completed") === "true"
  
  // New: Check if the user is blacklisted
  // Ensure your auth store or localStorage has this 'is_blacklisted' value
  const isBlacklisted = auth.user?.is_blacklisted || localStorage.getItem("is_blacklisted") === "true"

  // 2. BLACKLIST PROTECTION (Highest Priority)
  if (isBlacklisted && to.name !== "Blacklisted") {
    return { name: "Blacklisted" }
  }
  
  // Prevent non-blacklisted users from manually visiting the Blacklisted page
  if (!isBlacklisted && to.name === "Blacklisted") {
    if (!token) return { name: "Login" }
    return { name: "Landing" }
  }

  // 3. Global Auth Protection
  if (to.meta.requiresAuth && !token) {
    return { name: "Login" }
  }

  // 4. Login/Signup Redirection
  if (token && (to.name === "Login" || to.name === "Signup")) {
    if (role === "admin") return { name: "AdminDashboard" }
    return role === "student" ? { name: "StudentDashboard" } : { name: "CompanyDashboard" }
  }

  // 5. Onboarding Guard
  if (token && (role === "student" || role === "company")) {
    if (!isProfileDone && to.name !== "ProfileSetup") {
      return { name: "ProfileSetup" }
    }
    if (isProfileDone && to.name === "ProfileSetup") {
      return role === "student" ? { name: "StudentDashboard" } : { name: "CompanyDashboard" }
    }
  }

  // 6. Role-Based Route Protection
  if (to.meta.role && to.meta.role !== role) {
    if (role === 'admin') return { name: "AdminDashboard" }
    if (role === 'company') return { name: "CompanyDashboard" }
    if (role === 'student') return { name: "StudentDashboard" }
    return { name: "Landing" }
  }

  return true
})

export default router
