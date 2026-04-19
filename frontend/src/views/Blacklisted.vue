<template>
  <div class="blacklisted-wrapper">
    <div class="error-card">
      <h1 class="text-danger">Access Denied</h1>
      <p>Your account has been blacklisted by the Administrator.</p>
      <p>If you believe this is a mistake, please contact support.</p>
      <button @click="logout" class="btn-primary">Logout</button>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from "@/stores/auth";
import { useRouter } from "vue-router";

const auth = useAuthStore();
const router = useRouter();

function logout() {
  auth.logout(); // Clear the store and tokens
  router.push("/login");
}
</script>

<style scoped>
.blacklisted-wrapper {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #0f172a; /* Match your Deep Navy theme */
  color: #f8fafc;
}
.error-card {
  text-align: center;
  padding: 40px;
  background: #1e293b;
  border: 1px solid #ef4444;
  border-radius: 12px;
}
.text-danger { color: #ef4444; margin-bottom: 20px; }
</style>