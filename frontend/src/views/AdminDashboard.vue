<template>
  <div>
    <h2 class="text-center mb-2">Admin Dashboard</h2>
    <div class="row mb-2">
      <div class="col-md-3">
        <div class="border p-3 text-center">
          <h5>{{ stats.total_users }}</h5>
          <p>Total Users</p>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border p-3 text-center">
          <h5>{{ stats.total_lots }}</h5>
          <p>Parking Lots</p>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border p-3 text-center">
          <h5>{{ stats.total_spots }}</h5>
          <p>Total Spots</p>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border p-3 text-center">
          <h5>${{ stats.total_revenue.toFixed(2) }}</h5>
          <p>Total Revenue</p>
        </div>
      </div>
    </div>
    <div class="row mb-2">
      <div class="col-md-6">
        <div class="border p-3">
          <h5 class="mb-3">Reservations Overview</h5>
          <Bar :data="reservationChartData" :options="chartOptions" :height="150" :width="300" />
        </div>
      </div>
      <div class="col-md-6">
        <div class="border p-3">
          <h5 class="mb-3">Reservation Status</h5>
          <Pie :data="statusChartData" :options="chartOptions" :height="150" :width="300" />
        </div>
      </div>
    </div>
    <div class="row">
      <div class="col-md-6">
        <div class="border p-3">
          <h5 class="mb-3">Create Parking Lot</h5>
          <form @submit.prevent="createLot">
            <div class="mb-2">
              <label for="name" class="form-label">Name</label>
              <input type="text" class="form-control" id="name" v-model="lot.name" required>
            </div>
            <div class="mb-2">
              <label for="price" class="form-label">Price per hour</label>
              <input type="number" class="form-control" id="price" v-model="lot.price" required>
            </div>
            <div class="mb-2">
              <label for="address" class="form-label">Address</label>
              <input type="text" class="form-control" id="address" v-model="lot.address" required>
            </div>
            <div class="mb-2">
              <label for="pincode" class="form-label">Pin Code</label>
              <input type="text" class="form-control" id="pincode" v-model="lot.pincode" required>
            </div>
            <div class="mb-2">
              <label for="spots" class="form-label">Number of Spots</label>
              <input type="number" class="form-control" id="spots" v-model="lot.spots" required>
            </div>
            <div v-if="errorMessage" class="text-danger">{{ errorMessage }}</div>
            <button type="submit" class="btn w-100">Create Lot</button>
          </form>
        </div>
      </div>
      <div class="col-md-6">
        <div class="border p-3">
          <h5 class="mb-3">Parking Lots</h5>
          <div class="list-group">
            <div class="list-group-item d-flex justify-content-between align-items-center" v-for="lot in lots" :key="lot.id">
              <div v-if="!lot.editing" class="w-100">
                <strong>{{ lot.prime_location_name }}</strong> - {{ lot.address }} - ${{ lot.price }}/hr - {{ lot.number_of_spots }} spots
                <div class="mt-2">
                  <button class="btn btn-sm me-2" @click="startEdit(lot)">Edit</button>
                  <button class="btn btn-sm" @click="deleteLot(lot.id)">Delete</button>
                </div>
              </div>
              <form v-else @submit.prevent="updateLot(lot)" class="w-100">
                <div class="row">
                  <div class="col-6">
                    <input type="text" class="form-control mb-2" v-model="lot.prime_location_name" placeholder="Name" required>
                    <input type="number" class="form-control mb-2" v-model="lot.price" placeholder="Price" required>
                    <input type="text" class="form-control mb-2" v-model="lot.address" placeholder="Address" required>
                  </div>
                  <div class="col-6">
                    <input type="text" class="form-control mb-2" v-model="lot.pin_code" placeholder="Pin Code" required>
                    <input type="number" class="form-control mb-2" v-model="lot.number_of_spots" placeholder="Spots" required>
                    <button type="submit" class="btn btn-sm me-2">Save</button>
                    <button type="button" class="btn btn-sm" @click="cancelEdit(lot)">Cancel</button>
                  </div>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="row mt-4">
      <div class="col-12">
        <div class="border p-3">
          <h5 class="mb-3">Recent Reservations</h5>
          <div class="table-responsive">
            <table class="table table-striped">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>User</th>
                  <th>Parking Lot</th>
                  <th>Spot</th>
                  <th>Start Time</th>
                  <th>End Time</th>
                  <th>Cost</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="reservation in reservations" :key="reservation.id">
                  <td>{{ reservation.id }}</td>
                  <td>{{ reservation.user_username }}</td>
                  <td>{{ reservation.lot_name }}</td>
                  <td>{{ reservation.spot_id }}</td>
                  <td>{{ new Date(reservation.parking_timestamp).toLocaleString() }}</td>
                  <td>{{ reservation.leaving_timestamp ? new Date(reservation.leaving_timestamp).toLocaleString() : 'N/A' }}</td>
                  <td>${{ reservation.parking_cost ? reservation.parking_cost.toFixed(2) : 'N/A' }}</td>
                  <td>
                    <span class="badge" :class="reservation.status === 'Active' ? 'bg-warning' : 'bg-success'">
                      {{ reservation.status }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
    <div class="row mt-4">
      <div class="col-12">
        <div class="border p-3">
          <h5 class="mb-3">User Management</h5>
          <div class="list-group">
            <div class="list-group-item d-flex justify-content-between align-items-center" v-for="user in users" :key="user.id">
              <div>
                <strong>{{ user.username }}</strong> - {{ user.email }} - Role: <span class="badge bg-secondary">{{ user.role }}</span>
              </div>
              <button class="btn btn-sm" @click="deleteUser(user.id)" v-if="user.role !== 'admin'">Delete</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import { Bar, Pie } from 'vue-chartjs';
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale,
  ArcElement
} from 'chart.js';

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement);

export default {
  name: 'AdminDashboard',
  components: {
    Bar,
    Pie
  },
  data() {
    return {
      lots: [],
      lot: {
        name: '',
        price: '',
        address: '',
        pincode: '',
        spots: ''
      },
      users: [],
      errorMessage: '',
      stats: {
        total_users: 0,
        total_lots: 0,
        total_spots: 0,
        total_reservations: 0,
        active_reservations: 0,
        completed_reservations: 0,
        total_revenue: 0,
        monthly_reservations: 0
      },
      reservations: [],
      chartOptions: {
        responsive: false,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'top',
            labels: {
              color: '#333',
              font: {
                size: 12
              }
            }
          },
          tooltip: {
            enabled: true,
            backgroundColor: 'rgba(0,0,0,0.8)',
            titleColor: '#fff',
            bodyColor: '#fff',
            cornerRadius: 4,
            displayColors: false
          }
        },
        animation: {
          duration: 1000,
          easing: 'easeOutQuart'
        },
        scales: {
          x: {
            ticks: {
              color: '#333'
            },
            grid: {
              color: '#ddd'
            }
          },
          y: {
            ticks: {
              color: '#333'
            },
            grid: {
              color: '#ddd'
            }
          }
        }
      }
    };
  },
  computed: {
    reservationChartData() {
      return {
        labels: ['Total', 'Active', 'Completed', 'Monthly'],
        datasets: [{
          label: 'Reservations',
          data: [
            this.stats.total_reservations,
            this.stats.active_reservations,
            this.stats.completed_reservations,
            this.stats.monthly_reservations
          ],
          backgroundColor: [
            'rgba(100, 100, 100, 0.6)',
            'rgba(150, 150, 150, 0.6)',
            'rgba(200, 200, 200, 0.6)',
            'rgba(50, 50, 50, 0.6)'
          ],
          borderColor: [
            'rgba(100, 100, 100, 1)',
            'rgba(150, 150, 150, 1)',
            'rgba(200, 200, 200, 1)',
            'rgba(50, 50, 50, 1)'
          ],
          borderWidth: 1
        }]
      };
    },
    statusChartData() {
      return {
        labels: ['Active Reservations', 'Completed Reservations'],
        datasets: [{
          data: [this.stats.active_reservations, this.stats.completed_reservations],
          backgroundColor: [
            'rgba(100, 100, 100, 0.6)',
            'rgba(200, 200, 200, 0.6)'
          ],
          borderColor: [
            'rgba(100, 100, 100, 1)',
            'rgba(200, 200, 200, 1)'
          ],
          borderWidth: 1
        }]
      };
    }
  },
  mounted() {
    this.fetchLots();
    this.fetchUsers();
    this.fetchStats();
    this.fetchReservations();
  },
  methods: {
    async createLot() {
      this.errorMessage = '';
      try {
        const token = localStorage.getItem('token');
        await axios.post('http://localhost:5000/api/parking-lots', {
          prime_location_name: this.lot.name,
          price: parseFloat(this.lot.price),
          address: this.lot.address,
          pin_code: this.lot.pincode,
          number_of_spots: parseInt(this.lot.spots)
        }, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        alert('Lot created');
        this.lot = { name: '', price: '', address: '', pincode: '', spots: '' };
        this.fetchLots();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || 'An error occurred while creating the lot';
      }
    },
    async fetchLots() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/parking-lots', {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        this.lots = response.data.map(lot => ({ ...lot, editing: false }));
      } catch (error) {
        console.error('Failed to fetch lots');
      }
    },
    startEdit(lot) {
      lot.editing = true;
    },
    cancelEdit(lot) {
      lot.editing = false;
      this.fetchLots(); // Revert changes
    },
    async updateLot(lot) {
      try {
        const token = localStorage.getItem('token');
        await axios.put(`http://localhost:5000/api/parking-lots/${lot.id}`, {
          prime_location_name: lot.prime_location_name,
          price: parseFloat(lot.price),
          address: lot.address,
          pin_code: lot.pin_code,
          number_of_spots: parseInt(lot.number_of_spots)
        }, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        alert('Lot updated');
        lot.editing = false;
        this.fetchLots();
      } catch (error) {
        const message = error.response?.data?.message || 'Failed to update lot';
        alert(message);
      }
    },
    async deleteLot(lotId) {
      if (!confirm('Are you sure you want to delete this parking lot?')) return;
      try {
        const token = localStorage.getItem('token');
        await axios.delete(`http://localhost:5000/api/parking-lots/${lotId}`, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        alert('Lot deleted');
        this.fetchLots();
      } catch (error) {
        const message = error.response?.data?.message || 'Failed to delete lot';
        alert(message);
      }
    },
    async fetchUsers() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/users', {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        this.users = response.data;
      } catch (error) {
        console.error('Failed to fetch users');
      }
    },
    async deleteUser(userId) {
      if (!confirm('Are you sure you want to delete this user?')) return;
      try {
        const token = localStorage.getItem('token');
        await axios.delete(`http://localhost:5000/api/users/${userId}`, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        alert('User deleted');
        this.fetchUsers();
        this.fetchStats();
      } catch (error) {
        const message = error.response?.data?.message || 'Failed to delete user';
        alert(message);
      }
    },
    async fetchStats() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/admin/stats', {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        this.stats = response.data;
      } catch (error) {
        console.error('Failed to fetch stats');
      }
    },
    async fetchReservations() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/admin/reservations', {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        this.reservations = response.data;
      } catch (error) {
        console.error('Failed to fetch reservations');
      }
    }
  }
};
</script>
