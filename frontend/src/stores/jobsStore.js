// src/stores/jobsStore.js

import { defineStore } from "pinia"
import API from "@/services/api"
import { useApplicationStore } from "@/stores/applicationStore"

export const useJobsStore = defineStore("jobs", {
  state: () => ({
    jobs: [],
    loading: false
  }),

  actions: {
    async fetchJobs() {
      this.loading = true

      try {
        const res = await API.get("/api/jobs")
        this.jobs = (res.data || []).map((job) => ({
          ...job,
          id: job.id ?? job.job_id
        }))
      } catch (err) {
        console.error("Failed to fetch jobs", err)
      }

      this.loading = false
    },

    async applyToJob(jobId) {
      if (!jobId) {
        throw new Error("Invalid job id")
      }

      try {
        await API.post("/api/applications", { job_id: jobId })

        // refresh applications after applying
        const appStore = useApplicationStore()
        await appStore.fetchApplications()

      } catch (err) {
        console.error("Application failed", err)
      }
    },
    async fetchRecommendedJobs() {
      this.loading = true

      try {
        const res = await API.get("/api/jobs/recommended")
        this.jobs = (res.data || []).map((job) => ({
          ...job,
          id: job.id ?? job.job_id
        }))
      } catch (err) {
        console.error("Failed to fetch recommended jobs", err)
      }

      this.loading = false
    }
  }
})
