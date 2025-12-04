<template>
  <div class="row justify-content-center">
    <div class="col-md-6">
      <div class="card p-4">
        <div class="card-body text-center">
          <i class="bi bi-shield-lock-fill text-primary" style="font-size: 3rem;"></i>
          <h2 class="card-title mt-3">Login</h2>
          <form @submit.prevent="login">
            <div class="mb-3">
              <label for="username" class="form-label">
                <i class="bi bi-person-circle me-1"></i>Username
              </label>
              <input type="text" class="form-control" id="username" v-model="username" required>
            </div>
            <div class="mb-3">
              <label for="password" class="form-label">
                <i class="bi bi-key-fill me-1"></i>Password
              </label>
              <input type="password" class="form-control" id="password" v-model="password" required>
            </div>
            <button type="submit" class="btn btn-primary w-100">
              <i class="bi bi-box-arrow-in-right me-1"></i>Login
            </button>
          </form>
          <p class="mt-3">Don't have an account? <router-link to="/register" class="text-decoration-none">Register</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'Login',
  data() {
    return {
      username: '',
      password: ''
    };
  },
  methods: {
    async login() {
      try {
        const response = await axios.post('http://localhost:5000/auth/login', {
          username: this.username,
          password: this.password
        });
        localStorage.setItem('token', response.data.access_token);
        axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.access_token}`;
        if (response.data.role === 'admin') {
          this.$router.push('/admin');
        } else {
          this.$router.push('/user');
        }
      } catch (error) {
        const message = error.response?.data?.message || 'Login failed';
        alert(message);
      }
    }
  }
};
</script>
