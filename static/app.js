const form = document.getElementById("request-form");
const locationButton = document.getElementById("location-button");
const locationStatus = document.getElementById("location-status");
const submitButton = document.getElementById("submit-button");
const formMessage = document.getElementById("form-message");
let customerLocation = null;

locationButton.addEventListener("click", () => {
  if (!("geolocation" in navigator)) {
    locationStatus.textContent = "Location is not supported by this browser.";
    return;
  }
  locationButton.disabled = true;
  locationStatus.textContent = "Waiting for location permission…";
  navigator.geolocation.getCurrentPosition(
    (position) => {
      customerLocation = {
        latitude: position.coords.latitude,
        longitude: position.coords.longitude
      };
      locationStatus.textContent = "✓ Current location added";
      locationStatus.classList.add("success");
      submitButton.disabled = false;
      locationButton.disabled = false;
    },
    (error) => {
      const messages = {
        1: "Permission denied. Allow location access in browser settings.",
        2: "Location is currently unavailable. Try again.",
        3: "Location request timed out. Try again."
      };
      locationStatus.textContent = messages[error.code] || "Could not get your location.";
      locationButton.disabled = false;
    },
    { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 }
  );
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!customerLocation) {
    formMessage.textContent = "Please add your current location first.";
    return;
  }
  const values = new FormData(form);
  const payload = Object.fromEntries(values.entries());
  Object.assign(payload, customerLocation);
  submitButton.disabled = true;
  formMessage.textContent = "Submitting your request…";
  try {
    const response = await fetch("/api/requests", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Request could not be submitted.");
    formMessage.textContent = "Request submitted successfully. Request ID: " + result.request_id;
    form.reset();
    customerLocation = null;
    locationStatus.textContent = "Location not added";
    locationStatus.classList.remove("success");
  } catch (error) {
    formMessage.textContent = error.message;
  } finally {
    submitButton.disabled = !customerLocation;
  }
});
