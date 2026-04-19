import { defineStore } from "pinia"
import API from "@/services/api" //

export const useAuthStore = defineStore("auth", {

  state: () => ({
    token: localStorage.getItem("auth_token"),
    role: localStorage.getItem("role"),
    profileCompleted: localStorage.getItem("profile_completed") === "true",
    isBlocked: false
  }),

  actions: {

    async refreshUserStatus() {
      if (!this.token) return
      try {
        const res = await API.get("/api/profile") 
        this.isBlocked = res.data.is_blacklisted || false
        this.profileCompleted = true
        localStorage.setItem("profile_completed", "true")
        localStorage.setItem("is_blacklisted", String(this.isBlocked))
      } catch (err) {
        console.error("Failed to refresh user status", err)
      }
    },

    login(data) {
      this.token = data.auth_token
      this.role = data.role
      this.profileCompleted = Boolean(data.profile_completed)
      this.isBlocked = data.is_blacklisted || false // Sync during login

      localStorage.setItem("auth_token", this.token)
      localStorage.setItem("role", this.role)
      localStorage.setItem("profile_completed", String(this.profileCompleted))
      localStorage.setItem("is_blacklisted", String(this.isBlocked))
    },

    setProfileCompleted() {

      this.profileCompleted = true

      localStorage.setItem(
        "profile_completed",
        "true"
      )
    },

    logout() {

      this.token = null
      this.role = null
      this.profileCompleted = false

      localStorage.removeItem("auth_token")
      localStorage.removeItem("role")
      localStorage.removeItem("profile_completed")
      localStorage.removeItem("is_blacklisted")
    }
  }
})
