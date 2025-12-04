<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary shadow">
      <div class="container">
        <router-link class="navbar-brand fw-bold" to="/">
          <i class="bi bi-car-front-fill me-2"></i>Vehicle Parking App
        </router-link>
        <div class="navbar-nav ms-auto">
          <router-link class="nav-link" to="/login" v-if="!isLoggedIn">
            <i class="bi bi-box-arrow-in-right me-1"></i>Login
          </router-link>
          <router-link class="nav-link" to="/register" v-if="!isLoggedIn">
            <i class="bi bi-person-plus me-1"></i>Register
          </router-link>
          <a class="nav-link" href="#" @click="logout" v-if="isLoggedIn">
            <i class="bi bi-box-arrow-right me-1"></i>Logout
          </a>
        </div>
      </div>
    </nav>
    <div class="container mt-5">
      <router-view />
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'App',
  data() {
    return {
      isLoggedIn: false
    };
  },
  mounted() {
    const token = localStorage.getItem('token');
    if (token) {
      this.isLoggedIn = true;
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    }
  },
  methods: {
    logout() {
      localStorage.removeItem('token');
      this.isLoggedIn = false;
      this.$router.push('/login');
    }
  }
};
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  min-height: 100vh;
}
</style>
