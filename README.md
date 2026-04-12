# Get Into Politics – Interactive Learning Web Application

## Overview
This project is an interactive web application designed to help users understand UK politics in a simple, engaging, and accessible way. It combines educational content, real-world data, and interactive features to guide users through a structured learning journey.

The system allows users to:
- Learn how Parliament works
- Understand their local MP and constituency
- Explore why voting matters
- Compare their views with UK political parties
- Track their progress through a points-based system

---

## Key Features

### User Account System
- Register and login functionality
- Session-based authentication using Flask
- Account dashboard displaying username and total points
- Logout functionality

### Learning Environment
- Three structured learning pages:
    - Learn 1: How Parliament Works
    - Learn 2: Your MP and Constituency
    - Learn 3: Voting and Why It Matters
- Pages are protected and require login
- Content is partially retrieved from the backend
- Includes visualisations to support learning

### Data Visualisation
- Pie chart (Parliament roles)
- Doughnut chart (importance of voting)
- Bar chart (political alignment results)
- Implemented using Chart.js

### Postcode Lookup
- Users can enter a postcode
- Displays:
    - Constituency
    - MP name
    - Political party
    - Region
- Includes explanation of political representation

### Compare Your Views (Quiz)
- Three-question quiz
- Calculates alignment with UK political parties
- Displays result and alignment scores
- Includes a disclaimer for educational purposes

### Points System (Gamification)
- Users earn points for completing:
    - Each learning page
    - The comparison quiz
- Points stored in SQLite database
- Custom pop-up confirms points earned
- Account page displays total points

---

## Technologies Used

### Backend
- Python (Flask)
- SQLite (database)
- Flask sessions for authentication

### Frontend
- HTML
- CSS
- JavaScript (Fetch API)

### Libraries
- Chart.js (data visualisation)

---

## Project Structure

project_root/
│
├── backend/
│   ├── app.py
│   ├── database.db
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── menu.html
│   ├── account.html
│   ├── learn.html
│   ├── learn1.html
│   ├── learn2.html
│   ├── learn3.html
│   ├── compare.html
│
│
└── README.md

---

## How to Run the Project

### 1. Install Dependencies

Make sure Python is installed, then run:

pip install flask flask-cors requests

---

### 2. Start the Backend

Navigate to the backend folder and run:

python app.py

The backend will run on:

http://127.0.0.1:5050

---

### 3. Start the Frontend

Open a new terminal and run:

cd frontend  
python3 -m http.server 8000

---

### 4. Open the Application

In your browser, go to:

http://127.0.0.1:8000/index.html

---

## Important Notes

- The backend must be running for the application to function.
- The frontend must be served via a local HTTP server (not opened directly) to allow JavaScript fetch requests to work correctly.
- Some features require the user to be logged in (learning pages and points system).

---

## Design and Implementation Notes

- The application uses a client-server architecture, with a Flask backend handling authentication, data storage, and API routes.
- The frontend communicates with the backend using the Fetch API.
- A points-based progression system was implemented to enhance user engagement.
- Visualisations were used to improve understanding of abstract political concepts.
- A disclaimer was included in the quiz to address ethical considerations around political alignment.

---

## Limitations

- The quiz provides a simplified political alignment and is not fully representative of real-world political views.
- Security is basic and suitable for a prototype (e.g. limited validation and protection).
- The application is designed for educational purposes rather than production use.

---
## Project Access (OneDrive)

Due to file size/upload limitations, the full project package is available via OneDrive:
https://cityuni-my.sharepoint.com/:f:/g/personal/nadwa_ali_city_ac_uk/IgAZMxc5dioWT51nQIcfC7KEAaC7q_z7fn1Rz_oOfq4nKcY?e=2WQa7C

Please ensure you are logged in with a City University email address to access the files.

## Author

Nadwa Ali  
BSc Computer Science Final Project
