# RAMU AUTOMOBILE – Emergency Roadside Assistance

FastAPI website for RAMU AUTOMOBILE. Customers can submit a roadside assistance request and explicitly share their current GPS location. The backend sends the request to the owner's existing Microsoft Excel Online workbook through a Power Automate flow.

## Included
- Mobile-friendly emergency assistance form.
- Vehicle types: Load Auto, Passenger Auto, Tata Ace, Van, Bike, Car, Tractor, Truck.
- Browser GPS permission is requested only after the customer presses **Use My Current Location**.
- Latitude, longitude and a Google Maps link are sent with the request.
- Shop map, call and WhatsApp links.
- No local Excel file and no application database.

## Microsoft Excel Online connection (required before accepting requests)
The workbook URL alone is not an API endpoint. Connect the existing workbook using Power Automate:

1. Open the exact Excel Online workbook supplied by the owner.
2. In that workbook, create a table (for example, table name `EmergencyRequests`) with these column headers: `Request ID`, `Created At`, `Customer Name`, `Phone`, `Vehicle`, `Problem`, `Latitude`, `Longitude`, `Customer Map Link`, `Status`.
3. Create a Power Automate flow with an HTTP request trigger and an Excel Online (Business) **Add a row into a table** action. Select the owner's existing workbook and table. Map incoming JSON properties:
   - `request_id` → Request ID
   - `created_at` → Created At
   - `customer_name` → Customer Name
   - `phone` → Phone
   - `vehicle` → Vehicle
   - `problem` → Problem
   - `latitude` → Latitude
   - `longitude` → Longitude
   - `customer_map_link` → Customer Map Link
   - Set Status to `New`.
4. Copy the flow's generated HTTP POST URL and set it as the Render environment variable `EXCEL_FLOW_URL`. Keep this URL private; do not commit it to GitHub or share it publicly.
5. Deploy/redeploy the Render service.

Power Automate trigger and connector availability/licensing depend on the Microsoft account and plan. Keep the workbook private. Never share Microsoft passwords or OTPs.

## Run locally
```bash
pip install -r requirements.txt
EXCEL_FLOW_URL="your-private-flow-url" uvicorn main:app --reload
```

Browser geolocation requires HTTPS in production (Render provides HTTPS) or localhost during development.

## Render
This repository includes `render.yaml`. Create a new Web Service from this repository and add `EXCEL_FLOW_URL` as a secret environment variable. The service intentionally rejects submissions until Excel is connected; it will not claim a request was saved when the integration is not configured.

## Business details
RAMU AUTOMOBILE, Jothula Nehru Shopping Complex, Near MRO Office, Jaggampeta 533435, Andhra Pradesh, India.
Phone: +91 93912 85351. Service radius: 10 KM. Emergency assistance: 24/7.
