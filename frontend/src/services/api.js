import axios from "axios"

const API = axios.create({
  baseURL: "http://localhost:5000", // your Flask server
  headers: {
    "Content-Type": "application/json"
  }
})

// Attach auth token automatically
API.interceptors.request.use(config => {
  const token = localStorage.getItem("auth_token")
  if (token) {
    config.headers["Authentication-Token"] = token
  }
  return config
})

function extractApiErrorMessage(error) {
  const status = error?.response?.status
  const data = error?.response?.data

  if (!data) {
    return "Something went wrong. Please try again."
  }

  if (typeof data === "string") {
    return data
  }

  if (data.message) {
    return data.message
  }

  if (Array.isArray(data.errors) && data.errors.length > 0) {
    return data.errors[0]
  }

  if (data.errors && typeof data.errors === "object") {
    const firstValue = Object.values(data.errors)[0]
    if (Array.isArray(firstValue) && firstValue.length > 0) {
      return firstValue[0]
    }
    if (typeof firstValue === "string") {
      return firstValue
    }
  }

  if (status === 401) return "Unauthorized request."
  if (status === 403) return "You do not have permission for this action."
  if (status === 404) return "Requested resource not found."
  if (status >= 500) return "Server error. Please try again after a moment."

  return "Request failed."
}

API.interceptors.response.use(
  (response) => response,
  (error) => {
    const skipGlobal = error?.config?.meta?.skipGlobalErrorToast
    if (!skipGlobal && typeof window !== "undefined") {
      const message = extractApiErrorMessage(error)
      window.dispatchEvent(
        new CustomEvent("api-error", {
          detail: { message, status: error?.response?.status }
        })
      )
    }
    return Promise.reject(error)
  }
)

export default API
