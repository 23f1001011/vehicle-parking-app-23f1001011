import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import 'bootstrap/dist/css/bootstrap.min.css'
import axios from 'axios'

// set Authorization header if token exists in localStorage (preserve across page reloads)
const token = localStorage.getItem('token')
if (token) {
	axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
}

createApp(App).use(router).mount('#app')
