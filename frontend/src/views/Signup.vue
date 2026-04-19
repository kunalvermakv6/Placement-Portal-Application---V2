<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const name = ref('')
const email = ref('')
const password = ref('')
const role = ref('student')

import API from "@/services/api"

async function handleSignup() {
  try {
    await API.post("/api/register", {
      email: email.value,
      password: password.value,
      role: role.value,
      name: name.value
    })

    router.push("/login")
  } catch (error) {
    console.error(error.response?.data?.message || "Signup failed")
  }
}
</script>

<template>
  <div class="page-wrapper">

    <div class="signup-container">

      <h2 class="title">Create Your Account</h2>
      <p class="subtitle">
        Join the smarter placement network
      </p>

      <form @submit.prevent="handleSignup" class="form">

        <!-- Animated Role Toggle -->
        <div class="input-group">
          <label>Register As</label>

          <div class="role-toggle">
            <div
              class="slider"
              :class="role === 'company' ? 'slide-right' : 'slide-left'"
            ></div>

            <button
              type="button"
              class="toggle-option"
              @click="role = 'student'"
            >
              Student
            </button>

            <button
              type="button"
              class="toggle-option"
              @click="role = 'company'"
            >
              Company
            </button>
          </div>
        </div>

        <!-- Full Name -->
        <div class="input-group">
          <label>Full Name</label>
          <input
            type="text"
            v-model="name"
            placeholder="Enter your full name"
            required
          />
        </div>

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
            placeholder="Create a password"
            required
          />
        </div>

        
        <button class="btn-primary" type="submit">
          Create Account
        </button>

      </form>

      <div class="login-link">
        Already have an account?
        <span @click="router.push('/login')">
          Login
        </span>
      </div>

    </div>

  </div>
</template>

<style scoped>

/* Background */
.page-wrapper {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(circle at top, #1f2937, #0b0f19 70%);
  color: #e5e7eb;
  font-family: Inter, system-ui, sans-serif;
}

/* Container */
.signup-container {
  width: 100%;
  max-width: 420px;
  padding: 50px 40px;
  background: rgba(17, 24, 39, 0.9);
  backdrop-filter: blur(12px);
  border-radius: 16px;
  box-shadow: 0 25px 60px rgba(0,0,0,0.5);
}

/* Titles */
.title {
  font-weight: 700;
  text-align: center;
}

.subtitle {
  text-align: center;
  color: #9ca3af;
  margin-top: 8px;
  margin-bottom: 30px;
}

/* Input Groups */
.input-group {
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
}

.input-group label {
  font-size: 0.85rem;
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

.input-group input:focus {
  border-color: #6366f1;
  outline: none;
  box-shadow: 0 0 0 2px rgba(99,102,241,0.3);
}

/* Animated Toggle */
.role-toggle {
  position: relative;
  display: flex;
  background: #0f172a;
  border: 1px solid #374151;
  border-radius: 10px;
  overflow: hidden;
}

.slider {
  position: absolute;
  width: 50%;
  height: 100%;
  background: #6366f1;
  border-radius: 8px;
  transition: transform 0.25s ease;
  z-index: 0;
}

.slide-left {
  transform: translateX(0%);
}

.slide-right {
  transform: translateX(100%);
}

.toggle-option {
  flex: 1;
  padding: 12px;
  background: transparent;
  border: none;
  color: #e5e7eb;
  cursor: pointer;
  font-weight: 500;
  z-index: 1;
  transition: 0.2s ease;
}

.toggle-option:hover {
  color: white;
}

/* Primary Button */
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

/* Login link */
.login-link {
  margin-top: 20px;
  text-align: center;
  font-size: 0.9rem;
  color: #9ca3af;
}

.login-link span {
  color: #6366f1;
  cursor: pointer;
  margin-left: 5px;
}

.login-link span:hover {
  text-decoration: underline;
}

</style>