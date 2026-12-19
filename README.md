# FoodBridge – AI-Powered Food Waste Reduction Platform

FoodBridge is a Streamlit + Python + SQL prototype that helps donors publish surplus food and lets recipient organizations discover and request available listings.

## Technology
- Frontend: Streamlit
- Backend: Python
- Database: SQLite (SQL)
- AI feature: Explainable heuristic recommendation engine that ranks listings using freshness, quantity, category and urgency.

## Features
1. Dashboard with donation and sharing statistics
2. Add surplus food donations
3. Search and filter available food
4. AI-assisted recommendation ranking
5. Request food and manage listing status
6. Persistent local SQL database

## Run locally
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   Windows PowerShell:
   ```powershell
   python -m venv venv
   .\\venv\\Scripts\\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the application:
   ```bash
   streamlit run app.py
   ```

The browser opens the FoodBridge app. The SQLite database `foodbridge.db` is created automatically in the project folder.

## Database table
`donations` stores food name, category, quantity, unit, donor, pickup location, expiry date, contact, notes, status, claimant and creation timestamp.

## Project structure
```text
FoodBridge/
├── app.py
├── database.py
├── ai_engine.py
├── requirements.txt
├── README.md
└── foodbridge.db   # created automatically at first run
```

## Important note
The recommendation component is a transparent scoring algorithm, not a trained machine-learning model. FoodBridge does not certify food safety. A real deployment should add user authentication, verified organizations, privacy controls, audit logs, notifications, geospatial matching and food-safety compliance workflows.
