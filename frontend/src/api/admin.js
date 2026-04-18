import client from "./client";

export async function listAdminHospitals() {
  const response = await client.get("/admin/hospitals");
  return response.data;
}

export async function createHospital(payload) {
  const response = await client.post("/admin/hospitals", payload);
  return response.data;
}

export async function updateHospital(hospitalId, payload) {
  const response = await client.put(`/admin/hospitals/${hospitalId}`, payload);
  return response.data;
}

export async function listVaccines() {
  const response = await client.get("/admin/vaccines");
  return response.data;
}

export async function createVaccine(payload) {
  const response = await client.post("/admin/vaccines", payload);
  return response.data;
}

export async function addHospitalVaccine(hospitalId, payload) {
  const response = await client.post(`/admin/hospitals/${hospitalId}/vaccines`, payload);
  return response.data;
}

export async function updateHospitalVaccine(hospitalVaccineId, payload) {
  const response = await client.put(`/admin/hospital-vaccines/${hospitalVaccineId}`, payload);
  return response.data;
}

export async function createSlotCapacities(hospitalVaccineId, payload) {
  const response = await client.post(`/admin/hospital-vaccines/${hospitalVaccineId}/slots`, payload);
  return response.data;
}

export async function getHospitalBookings(hospitalId, date) {
  const response = await client.get(`/admin/hospitals/${hospitalId}/bookings`, {
    params: { date }
  });
  return response.data;
}

export async function getDashboardSummary() {
  const response = await client.get("/admin/dashboard/summary");
  return response.data;
}
