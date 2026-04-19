<script setup>
import { ref } from "vue"
import { useRouter } from "vue-router"
import { useAuthStore } from "@/stores/auth"
import API from "@/services/api"

const router = useRouter()
const auth = useAuthStore()

const email = ref("")
const password = ref("")
const errorMsg = ref("")

async function handleLogin() {
  try {
    const response = await API.post("/api/login", {
      email: email.value,
      password: password.value
    })

    const data = response.data.user_details
    const role = data.roles[0]
    const profileCompleted = Boolean(data.profile_completed)

    auth.login({
      auth_token: data.auth_token,
      role,
      profile_completed: profileCompleted,
      is_blacklisted: false
    })

    // Redirect based on profile completion
    if (!profileCompleted) {
      router.push("/Setup")
      return
    }

    // Redirect based on role
    if (role === "student") {
      router.push("/student-dashboard")
    } 
    else if (role === "company") {
      router.push("/company-dashboard")
    } 
    else if (role === "admin") {
      router.push("/admin-dashboard")
    } 
    else {
      router.push("/")
    }

  } catch (error) {
    console.error("Login failed:", error)
    errorMsg.value =
      error.response?.data?.message ||
      "Invalid email or password"
  }
}
</script>


<template>
  <div class="page-wrapper">

    <div class="login-container">

      <h2 class="title">Welcome Back</h2>
      <p class="subtitle">
        Sign in to continue
      </p>

      <form @submit.prevent="handleLogin">

        <!-- Email -->
        <div class="input-group">
          <label>Email</label>
          <input
            type="email"
            v-model="email"
            placeholder="Enter your email"
            required
          />
        </div>

        <!-- Password -->
        <div class="input-group">
          <label>Password</label>
          <input
            type="password"
            v-model="password"
            placeholder="Enter your password"
            required
          />
        </div>

        <!-- Login button -->
        <button class="btn-primary" type="submit">
          Login
        </button>

        <!-- Error message -->
        <p v-if="errorMsg" class="error">
          {{ errorMsg }}
        </p>

      </form>

      <!-- Signup link -->
      <div class="signup-link">
        Don’t have an account?
        <span @click="router.push('/signup')">
          Create one
        </span>
      </div>

    </div>

  </div>
</template>

<style scoped>

/* Page background */
.page-wrapper {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(circle at top, #1f2937, #0b0f19 70%);
  color: #e5e7eb;
  font-family: Inter, system-ui, sans-serif;
}

/* Login card */
.login-container {
  width: 100%;
  max-width: 420px;
  padding: 50px 40px;
  background: rgba(17,24,39,0.95);
  border-radius: 16px;
  box-shadow: 0 20px 50px rgba(0,0,0,0.5);
}

/* Title */
.title {
  text-align: center;
  font-weight: 700;
  font-size: 24px;
}

/* Subtitle */
.subtitle {
  text-align: center;
  color: #9ca3af;
  margin-top: 6px;
  margin-bottom: 30px;
}

/* Input groups */
.input-group {
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
}

.input-group label {
  font-size: 13px;
  margin-bottom: 6px;
  color: #9ca3af;
}

.input-group input {
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #374151;
  background: #0f172a;
  color: #e5e7eb;
  transition: 0.2s ease;
}

/* Input focus */
.input-group input:focus {
  outline: none;
  border-color: #6366f1;
  box-shadow: 0 0 0 2px rgba(99,102,241,0.25);
}

/* Login button */
.btn-primary {
  width: 100%;
  padding: 14px;
  margin-top: 10px;
  border-radius: 8px;
  border: none;
  background: #6366f1;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: 0.2s ease;
}

.btn-primary:hover {
  background: #4f46e5;
}

/* Error message */
.error {
  color: #ef4444;
  text-align: center;
  margin-top: 12px;
  font-size: 14px;
}

/* Signup section */
.signup-link {
  margin-top: 20px;
  text-align: center;
  font-size: 14px;
  color: #9ca3af;
}

.signup-link span {
  color: #6366f1;
  cursor: pointer;
  margin-left: 5px;
}

.signup-link span:hover {
  text-decoration: underline;
}

</style>
