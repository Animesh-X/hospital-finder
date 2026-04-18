import client from "./client";

export async function searchHospitals(params) {
  const sanitized = Object.fromEntries(
    Object.entries(params).filter(([, value]) => value !== "" && value !== null && value !== undefined)
  );
  const response = await client.get("/hospitals", { params: sanitized });
  return response.data;
}

export async function getHospitalDetail(hospitalId) {
  const response = await client.get(`/hospitals/${hospitalId}`);
  return response.data;
}

export async function getHospitalAvailability(hospitalId, params) {
  const response = await client.get(`/hospitals/${hospitalId}/availability`, { params });
  return response.data;
}
