# VwaNou - Community Safety Platform

**English** · [Français](README.fr.md)

![CI status](https://github.com/Leddycia/VwaNou/actions/workflows/ci.yml/badge.svg)

VwaNou is a modern interactive mapping web app that brings together the reporting, display and alerting of safety incidents within a community. The platform directly connects citizens, verified entities (NGOs, journalists, police) and administrators, so that people can help each other on a map in real time.

## Main features

1. **Real-time map**: an interactive map view (Leaflet) to explore incidents by location.
2. **Geolocated reports**: users can report incidents with GPS tracking (silent following), which keeps the coordinates accurate to the second.
3. **Smart alert widgets**: a dynamic banner that rates how urgent a situation is (KRITIK, SISPÈK, ENFO) and a "Glassmorphism" monitoring sidebar with live statistics.
4. **Danger zones (ZonePolygon)**: safety polygons drawn from the Admin dashboard to mark out areas at risk.
5. **Identity checks and moderation**: a complete system for community validation of incidents and for requesting "SuperUse" roles (certified police officers and civil servants).

## Architecture and technologies

The system is fully decoupled (frontend / backend):

### Frontend (client interface)
- **Framework**: React 19 with Vite.js and a strict TypeScript setup.
- **UI design**: custom premium *Glassmorphism* theme (floating UI without heavy borders).
- **Mapping**: `react-leaflet`, with camera controls, interactive incident markers and native user geolocation.

### Backend (server)
- **API**: complete FastAPI service, fast to run and with asynchronous documentation (Python).
- **Database**: PostgreSQL with the SQLAlchemy ORM.
- **Security**: JWT authentication and a robust permission model with modular accreditations (citizen, admin, superuser).

## 📦 Local installation and deployment

To run VwaNou in a development environment:

### 1. Backend (start the FastAPI API and PostgreSQL)
1. Activate your Python virtual environment:
   `./backend/.venv_backend/Scripts/activate`
2. Install the packages (if needed) from `requirements.txt` with pip.
3. Set up your local `.env` to connect PostgreSQL (for example: `DATABASE_URL=postgresql+psycopg2://postgres:YourPassword@127.0.0.1:5432/vwanou`).
4. Start the server with uvicorn:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

### 2. Frontend (start the Vite web interface)
1. Install the packages with `npm install`
2. Start the development server:
   ```bash
   npm run dev
   ```
3. The app is then available at `http://localhost:5173`.
