<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function goToLogin() {
  router.push('/login')
}

function goToSignup() {
  router.push('/signup')
}
</script>

<template>
  <div class="main-wrapper min-vh-100">

    <!-- NAVBAR -->
    <nav class="container-fluid px-5 py-3 d-flex justify-content-between align-items-center nav-custom">
      <h3 class="fw-bold m-0 brand-text">Placement Services</h3>

      <div>
        <button class="btn btn-outline-custom me-2" @click="goToLogin">
          Login
        </button>
        <button class="btn btn-custom" @click="goToSignup">
          Sign Up
        </button>
      </div>
    </nav>

    <!-- HERO -->
    <section class="container-fluid px-5 py-5 hero-section">
      <div class="row align-items-center">

        <div class="col-lg-6 mb-4 mb-lg-0">
          <h1 class="display-3 fw-bold hero-title">
            India’s #1 Platform
          </h1>

          <p class="lead hero-sub mt-3">
            For Students, Internships and Careers
          </p>

          <button class="btn btn-custom btn-lg mt-4 shadow-sm" @click="goToSignup">
            Get Started
          </button>
        </div>

        <div class="col-lg-6 text-center">
          <div class="hero-card p-0  ">
            <img src="../assets/Hero-image.png" alt="Hero Image" class="img-fluid">
          </div>
        </div>

      </div>
    </section>

    <!-- FEATURES -->
    <section class="container-fluid px-5 py-5 features-section">
      <div class="row text-center">

        <div class="col-md-4 mb-4">
          <h2 class="fw-bold feature-number">1000+</h2>
          <h5>Companies</h5>
          <p class="feature-text">
            Top recruiters onboarded
          </p>
        </div>

        <div class="col-md-4 mb-4">
          <h2 class="fw-bold feature-number">Verified</h2>
          <h5>Jobs</h5>
          <p class="feature-text">
            Authentic listings only
          </p>
        </div>

        <div class="col-md-4 mb-4">
          <h2 class="fw-bold feature-number">Fast</h2>
          <h5>Applications</h5>
          <p class="feature-text">
            One-click apply
          </p>
        </div>

      </div>
    </section>

    <!-- FOOTER -->
    <footer class="container-fluid px-5 py-4 footer-custom">
      <div class="d-flex flex-column flex-md-row justify-content-between align-items-center">

        <div class="d-flex gap-4 fs-5">
          <a href="#" class="footer-icon">
            <i class="bi bi-linkedin"></i>
          </a>

          <a href="#" class="footer-icon">
            <i class="bi bi-github"></i>
          </a>

          <a href="#" class="footer-icon">
            <i class="bi bi-envelope-fill"></i>
          </a>
        </div>

        <p class="footer-copy mb-0 mt-3 mt-md-0">
          © 2026 Placement Services
        </p>

      </div>
    </footer>

  </div>
</template>

<style scoped>



/* Base */
.main-wrapper {
  background-color: #0f172a; /* deep slate */
  color: #e2e8f0;
}

/* Navbar */
.nav-custom {
  background: #111827;
  border-bottom: 1px solid #1f2937;
}

.brand-text {
  color: #10b981;
}

/* Hero */
.hero-section {
  background: #0f172a;
}

.hero-title {
  color: #f8fafc;
}

.hero-sub {
  color: #94a3b8;
}

.hero-card {
  background: #1e293b;
  border-radius: 16px;
  box-shadow: 0 15px 40px rgba(0,0,0,0.4);
}

/* Features */
.features-section {
  background: #111827;
}

.feature-number {
  color: #10b981;
}

.feature-text {
  color: #94a3b8;
}

/* Footer */
.footer-custom {
  background: #0f172a;
  border-top: 1px solid #1f2937;
}

.footer-icon {
  color: #cbd5e1;
  transition: all 0.2s ease;
}

.footer-icon:hover {
  color: #10b981;
  transform: translateY(-3px);
}

.footer-copy {
  color: #94a3b8;
}

/* Buttons */
.btn-custom {
  background-color: #10b981;
  color: #0f172a;
  border: none;
}

.btn-custom:hover {
  background-color: #059669;
  color: #ffffff;
}

.btn-outline-custom {
  border: 1px solid #10b981;
  color: #10b981;
  background: transparent;
}

.btn-outline-custom:hover {
  background-color: #10b981;
  color: #0f172a;
}

/* Button animation */
button {
  transition: all 0.2s ease;
}

</style>