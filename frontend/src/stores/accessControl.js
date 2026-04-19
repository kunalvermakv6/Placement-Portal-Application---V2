// src/stores/accessControl.js
import { defineStore } from "pinia"
import API from "@/services/api"

export const useAccessStore = defineStore("accessControl", {
  state: () => ({
    canPostJobs: false,
    approvalStatus: "Pending",
    isBlacklisted: false,
    loading: false
  }),

  actions: {
    async checkPermissions() {
      this.loading = true;
      try {
        // 1. Fetch the latest profile and user status
        const res = await API.get("/api/profile");
        
        // 2. Extract the data based on your backend structure
        const profileData = res.data.profile; 
        this.isBlacklisted = res.data.is_blacklisted || false;

        if (profileData) {
          this.approvalStatus = profileData.approval_status || "Pending";

          // 3. Logic: Only allow posting if Approved AND NOT Blacklisted
          this.canPostJobs = (
            this.approvalStatus.toLowerCase() === "approved" && 
            !this.isBlacklisted
          );
        }

        console.log("Access Logic Sync:", { 
          status: this.approvalStatus, 
          blacklisted: this.isBlacklisted,
          canPost: this.canPostJobs 
        });

      } catch (err) {
        console.error("Access check failed:", err);
        this.canPostJobs = false; // Safe default
      } finally {
        this.loading = false;
      }
    }
  }
});