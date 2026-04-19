<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue"

const globalError = ref({ show: false, message: "" })
let hideTimer = null

function onApiError(event) {
  const message = event?.detail?.message || "Something went wrong."
  globalError.value = { show: true, message }

  if (hideTimer) {
    clearTimeout(hideTimer)
  }
  hideTimer = setTimeout(() => {
    globalError.value.show = false
  }, 4500)
}

onMounted(() => {
  window.addEventListener("api-error", onApiError)
})

onBeforeUnmount(() => {
  window.removeEventListener("api-error", onApiError)
  if (hideTimer) {
    clearTimeout(hideTimer)
  }
})
</script>

<template>
  <div
    v-if="globalError.show"
    class="global-error-toast"
    role="alert"
    aria-live="assertive"
  >
    {{ globalError.message }}
  </div>
  <router-view />
</template>

<style>
html, body {
  background-color: #0f172a;
  margin: 0;
  padding: 0;
}

.global-error-toast {
  position: fixed;
  top: 16px;
  right: 16px;
  z-index: 5000;
  max-width: 420px;
  padding: 10px 14px;
  border-radius: 8px;
  background: rgba(239, 68, 68, 0.95);
  color: #fff;
  font-weight: 600;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(255, 255, 255, 0.2);
}
</style>
