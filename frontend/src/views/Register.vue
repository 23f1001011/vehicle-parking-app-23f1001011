<template>
  <div class="row justify-content-center">
    <div class="col-md-6">
      <div class="card p-4">
        <div class="card-body text-center">
          <i class="bi bi-person-plus-fill text-primary" style="font-size: 3rem;"></i>
          <h2 class="card-title mt-3">Register</h2>
          <form @submit.prevent="register">
            <div class="mb-3">
              <label for="username" class="form-label">
                <i class="bi bi-person-circle me-1"></i>Username
              </label>
              <input type="text" class="form-control" id="username" v-model="username" required>
            </div>
            <div class="mb-3">
              <label for="email" class="form-label">
                <i class="bi bi-envelope-fill me-1"></i>Email
              </label>
              <input type="email" class="form-control" id="email" v-model="email" required>
            </div>
            <div class="mb-3">
              <label for="password" class="form-label">
                <i class="bi bi-key-fill me-1"></i>Password
              </label>
              <input type="password" class="form-control" id="password" v-model="password" required>
            </div>
            <button type="submit" class="btn btn-primary w-100">
              <i class="bi bi-person-plus me-1"></i>Register
            </button>
          </form>
          <p class="mt-3">Already have an account? <router-link to="/login" class="text-decoration-none">Login</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'Register',
  data() {
    return {
      username: '',
      email: '',
      password: ''
    };
  },
  methods: {
    async register() {
      try {
        await axios.post('http://localhost:5000/auth/register', {
          username: this.username,
          email: this.email,
          password: this.password
        });
        alert('Registration successful');
        this.$router.push('/login');
      } catch (error) {
        const message = error.response?.data?.message || 'Registration failed';
        alert(message);
      }
    }
  }
};
</script>
