import { defineStore } from "pinia"
import API from "@/services/api"

export const useCompanyJobsStore = defineStore("companyJobs", {
  state: () => ({
    jobs: [],
    loading: false
  }),

  actions: {

    async fetchCompanyJobs() {
      this.loading = true

      try {
        const res = await API.get("/api/company/jobs")
        this.jobs = res.data
      } catch (err) {
        console.error("Failed to load company jobs", err)
      }

      this.loading = false
    },

    async createJob(jobData) {
      try {
        await API.post("/api/jobs", jobData)
        await this.fetchCompanyJobs()
      } catch (err) {
        console.error("Job creation failed", err)
      }
    },

    async closeJob(jobId) {
      try {
        await API.delete(`/api/jobs/${jobId}`)
        await this.fetchCompanyJobs()
      } catch (err) {
        console.error("Failed to close job", err)
      }
    }

  }
})