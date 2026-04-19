// src/stores/applicationStore.js

import { defineStore } from "pinia"
import API from "@/services/api"

export const useApplicationStore = defineStore("applications", {
  state: () => ({
    applications: [],
    loading: false
  }),

  actions: {
    async fetchApplications() {
      this.loading = true

      try {
        const res = await API.get("/api/applications")
        this.applications = res.data
      } catch (err) {
        console.error("Failed to load applications", err)
      }

      this.loading = false
    }
  }
})