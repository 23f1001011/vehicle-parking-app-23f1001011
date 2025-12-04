<template>
  <div>
    <h2 class="text-center mb-4">User Dashboard</h2>
    <div class="row">
      <div class="col-md-6">
        <div class="card">
          <div class="card-header bg-primary text-white">
            <h5 class="card-title mb-0">Available Parking Lots</h5>
          </div>
          <div class="card-body">
            <div class="list-group">
              <div class="list-group-item d-flex justify-content-between align-items-center" v-for="lot in lots" :key="lot.id">
                <div>
                  <strong>{{ lot.prime_location_name }}</strong> - ${{ lot.price }}/hr
                </div>
                <button class="btn btn-primary btn-sm" @click="viewSpots(lot.id)">
                  View Spots
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-6" v-if="selectedLot">
        <div class="card">
          <div class="card-header bg-success text-white">
            <h5 class="card-title mb-0">Available Spots for {{ selectedLotName }}</h5>
          </div>
          <div class="card-body">
            <div class="list-group">
              <div class="list-group-item d-flex justify-content-between align-items-center" v-for="spot in spots" :key="spot.id">
                <div>
                  Spot {{ spot.id }}
                </div>
                <button class="btn btn-success btn-sm" @click="reserveSpot(spot.id)">
                  Reserve
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="row mt-4">
      <div class="col-md-6">
        <div class="card">
          <div class="card-header bg-secondary text-white">
            <h5 class="card-title mb-0">Notification Settings</h5>
          </div>
          <div class="card-body">
            <div class="mb-3">
              <label class="form-label">Daily reminder time (HH:MM)</label>
              <input type="time" class="form-control" v-model="daily_reminder_time">
            </div>
            <div class="mb-3">
              <label class="form-label">Notification method</label>
              <select class="form-select" v-model="notification_method">
                <option value="email">Email</option>
                <option value="google_chat">Google Chat (webhook)</option>
                <option value="sms">SMS</option>
              </select>
            </div>
            <div class="mb-3" v-if="notification_method === 'google_chat'">
              <label class="form-label">Google Chat webhook URL</label>
              <input type="text" class="form-control" v-model="google_chat_webhook_url" placeholder="https://chat.googleapis.com/v1/...">
            </div>
            <div class="mb-3" v-if="notification_method === 'sms'">
              <label class="form-label">Phone number</label>
              <input type="text" class="form-control" v-model="phone_number" placeholder="+1...">
            </div>
            <button class="btn btn-primary" @click="saveNotificationSettings">Save</button>
          </div>
        </div>
      </div>

      <div class="col-md-6">
        <div class="card">
          <div class="card-header bg-dark text-white">
            <h5 class="card-title mb-0">Export Parking History (CSV)</h5>
          </div>
          <div class="card-body">
            <p class="text-muted">Generate an export of your parking reservations. You will be notified (email or other preferred channel) when the file is ready.</p>
            <button class="btn btn-success mb-3" :disabled="exportLoading" @click="triggerExport">
              <span v-if="!exportLoading">Start CSV Export</span>
              <span v-else>Export queued…</span>
            </button>

            <h6>Available exports</h6>
            <ul class="list-group">
              <li v-if="exportsList.length === 0" class="list-group-item text-muted">No exports yet.</li>
              <li class="list-group-item d-flex justify-content-between align-items-center" v-for="exp in exportsList" :key="exp.filename">
                <div>{{ exp.filename }}</div>
                <a :href="exp.url" target="_blank" class="btn btn-outline-primary btn-sm">Download</a>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
    <div class="row mt-4">
      <div class="col-md-6">
        <div class="card">
          <div class="card-header bg-warning text-dark">
            <h5 class="card-title mb-0">Active Reservations</h5>
          </div>
          <div class="card-body">
            <div class="list-group" v-if="activeReservations.length > 0">
              <div class="list-group-item d-flex justify-content-between align-items-center" v-for="reservation in activeReservations" :key="reservation.id">
                <div>
                  <strong>Spot {{ reservation.spot_id }}</strong> at {{ reservation.lot_name }}<br>
                  <small>Reserved: {{ new Date(reservation.parking_timestamp).toLocaleString() }} - ${{ reservation.price_per_hour }}/hr</small>
                </div>
                <button class="btn btn-danger btn-sm" @click="releaseSpot(reservation.id)">
                  Release
                </button>
              </div>
            </div>
            <p v-else class="text-muted">No active reservations.</p>
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card">
          <div class="card-header bg-info text-white">
            <h5 class="card-title mb-0">Completed Reservations</h5>
          </div>
          <div class="card-body">
            <div class="list-group" v-if="completedReservations.length > 0">
              <div class="list-group-item" v-for="reservation in completedReservations" :key="reservation.id">
                <strong>Spot {{ reservation.spot_id }} at {{ reservation.lot_name }}</strong><br>
                <small>Parked: {{ new Date(reservation.parking_timestamp).toLocaleString() }}</small><br>
                <small>Left: {{ new Date(reservation.leaving_timestamp).toLocaleString() }}</small><br>
                Cost: ${{ reservation.parking_cost ? reservation.parking_cost.toFixed(2) : 'N/A' }}
              </div>
            </div>
            <p v-else class="text-muted">No completed reservations.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'UserDashboard',
  data() {
    return {
      lots: [],
      spots: [],
      selectedLot: null,
      selectedLotName: '',
      reservations: [],
      // notification settings
      daily_reminder_time: null,
      notification_method: 'email',
      google_chat_webhook_url: null,
      phone_number: null,

      // csv exports
      exportLoading: false,
      exportsList: []
    };
  },
  computed: {
    activeReservations() {
      return this.reservations.filter(r => !r.leaving_timestamp);
    },
    completedReservations() {
      return this.reservations.filter(r => r.leaving_timestamp);
    }
  },
  mounted() {
    this.fetchLots();
    this.fetchReservations();
    this.fetchNotificationSettings();
    this.fetchExports();
  },
  methods: {
    async fetchLots() {
      try {
        const response = await axios.get('http://localhost:5000/api/parking-lots');
        this.lots = response.data;
      } catch (error) {
        console.error('Failed to fetch lots');
      }
    },
    async viewSpots(lotId) {
      try {
        const response = await axios.get(`http://localhost:5000/api/available-spots/${lotId}`);
        this.spots = response.data;
        this.selectedLot = lotId;
        this.selectedLotName = this.lots.find(l => l.id === lotId).prime_location_name;
      } catch (error) {
        console.error('Failed to fetch spots');
      }
    },
    async reserveSpot(spotId) {
      try {
        await axios.post('http://localhost:5000/api/reserve-spot', { spot_id: spotId });
        alert('Spot reserved');
        this.viewSpots(this.selectedLot);
        this.fetchReservations();
      } catch (error) {
        alert('Failed to reserve spot');
      }
    },
    async fetchReservations() {
      try {
        const response = await axios.get('http://localhost:5000/api/my-reservations');
        this.reservations = response.data;
      } catch (error) {
        console.error('Failed to fetch reservations');
      }
    },
    async fetchNotificationSettings() {
      try {
        const r = await axios.get('http://localhost:5000/api/user/notification-settings');
        const data = r.data;
        this.daily_reminder_time = data.daily_reminder_time;
        this.notification_method = data.notification_method || 'email';
        this.google_chat_webhook_url = data.google_chat_webhook_url;
        this.phone_number = data.phone_number;
      } catch (err) {
        console.error('Failed to load notification settings');
      }
    },
    async saveNotificationSettings() {
      try {
        await axios.put('http://localhost:5000/api/user/notification-settings', {
          daily_reminder_time: this.daily_reminder_time,
          notification_method: this.notification_method,
          google_chat_webhook_url: this.google_chat_webhook_url,
          phone_number: this.phone_number
        });
        alert('Notification settings updated');
      } catch (err) {
        const msg = err.response?.data?.message || 'Failed to update settings';
        alert(msg);
      }
    },

    async fetchExports() {
      try {
        const r = await axios.get('http://localhost:5000/api/exports');
        this.exportsList = r.data || [];
      } catch (err) {
        console.error('Failed to fetch exports');
      }
    },

    async triggerExport() {
      try {
        this.exportLoading = true;
        await axios.post('http://localhost:5000/api/export/csv');
        alert('CSV export started — you will be notified when it completes.');
        // refresh available exports (the new file may not be immediate)
        setTimeout(() => {
          this.fetchExports();
          this.exportLoading = false;
        }, 2000);
      } catch (err) {
        this.exportLoading = false;
        alert('Failed to start export');
      }
    },
    async releaseSpot(reservationId) {
      try {
        await axios.post(`http://localhost:5000/api/release-spot/${reservationId}`);
        alert('Spot released');
        this.fetchReservations();
        if (this.selectedLot) {
          this.viewSpots(this.selectedLot);
        }
      } catch (error) {
        alert('Failed to release spot');
      }
    }
  }
};
</script>
