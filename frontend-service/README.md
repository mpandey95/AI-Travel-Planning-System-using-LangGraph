# ✈️ Travel Planner Streamlit Web App (frontend-service)

This is the user-facing web interface. It provides login controls, pipeline progress monitoring, and interactive itinerary visualization.

---

## ⚙️ Specifications

- **Default Port**: `8505` (runs on container port `8501`)
- **Framework**: Streamlit / Python
- **API Mappings**:
  * **Auth URL**: `http://auth-service:8001`
  * **Backend URL**: `http://backend-service:8002`

---

## 🎨 Design System & Visual Elements
- **Glassmorphism CSS & Dark Palette**: Built on HSL colors with customized Streamlit CSS overrides.
- **Dynamic Stepper Progress**: Displays the execution progress of backend agents (`flight_agent` -> `hotel_agent` -> `itinerary_agent` -> `final_agent`) in real time.
- **Structured Visual Cards**: Renders search fallback options and flight schedules using clean HTML elements with direct "Book/View" links.
- **Interactive Day-by-Day Accordions**: Parses the final markdown into day-by-day expandable timeline views.
- **Admin Control Panel**: Allows administrators to oversee users and manage generated plan files.
