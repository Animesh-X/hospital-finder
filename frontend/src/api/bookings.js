import client from "./client";

export async function createBooking(payload) {
  const response = await client.post("/bookings", payload);
  return response.data;
}

export async function listMyBookings() {
  const response = await client.get("/bookings/my");
  return response.data;
}

export async function cancelBooking(bookingId) {
  const response = await client.patch(`/bookings/${bookingId}/cancel`);
  return response.data;
}

export async function modifyBooking(bookingId, payload) {
  const response = await client.patch(`/bookings/${bookingId}/modify`, payload);
  return response.data;
}
