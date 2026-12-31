# 🌱 SwachhaCity – Unified Smart City & Environmental Action Platform

**Making cities cleaner, smarter, and more accountable through collective action.**

SwachhaCity is a unified civic and environmental platform designed to bridge the gap between citizens, communities, and civic authorities. It transforms everyday civic responsibility into meaningful collective action by making problems visible, participation easier, and community impact measurable.

Developed as a working prototype for **Incursion 2027 – 24-Hour National Level Hackathon**.

---

## 🌍 About the Project

Cities face interconnected challenges such as improper waste management, damaged infrastructure, air pollution, and limited citizen participation.

Traditional reporting systems are often disconnected, making it difficult for citizens to report problems, track progress, or participate in meaningful environmental initiatives.

**EcoNova addresses these challenges through one centralized digital platform.**

It brings civic issue reporting, environmental awareness, community participation, volunteer coordination, and administrative management together in a unified ecosystem.

### Our Three Core Principles

1. **Make problems visible** – Enable citizens to report civic and environmental concerns.
2. **Make action easy** – Connect people with community initiatives and volunteering opportunities.
3. **Make impact rewarding** – Encourage participation through recognition, points, and community engagement.

---

## ✨ Key Features

### 🏙️ Civic Issue Management
- Report civic problems and infrastructure-related issues.
- Submit issue details with photographs and location information.
- Track reported issues and their status.
- Support transparent issue management.

### 🌿 Environmental Awareness
- Environmental and pollution-related reporting.
- Air quality information and environmental awareness.
- Localized insights into pollution concerns.
- Encourage responsible environmental practices.

### 🤝 Community Participation
- Cleaning drive proposals and management.
- Volunteer participation and coordination.
- Community feedback and engagement.
- Opportunities for collective environmental action.

### 🏆 Engagement & Recognition
- Community participation and contribution tracking.
- Points and leaderboard-based engagement.
- Encourage consistent civic and environmental responsibility.

### 🔐 Authentication & Role Management
- Unified authentication system.
- Google OAuth integration through Supabase.
- Email-based OTP authentication.
- Citizen, NGO, and administrator roles.
- Role-based access and profile management.

**Authentication testing notice:** Google OAuth is currently in a controlled testing phase. Access is restricted to selected test accounts while new-user registration and authentication are being finalized. The prototype should not be considered open to unrestricted public sign-up yet.

### 🛡️ Administrative Management
- Centralized management of civic and environmental activities.
- User and role management.
- Issue and drive management.
- Feedback and transaction records.

---

## 🧰 Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML5, CSS3, JavaScript |
| Database | Supabase PostgreSQL |
| Authentication | Supabase Auth, Google OAuth |
| Hosting | Vercel |
| Version Control | Git, GitHub |

---

## 🏗️ System Architecture

```text
                 CITIZENS / NGOs / ADMINS
                           |
                           v
                  EcoNova Web Interface
                  HTML / CSS / JavaScript
                           |
                           v
                    Flask Backend
                     Python / Flask
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
         Authentication  Civic       Environmental
         & User Roles    Management  Management
             |             |             |
             +-------------+-------------+
                           |
                           v
                    Supabase Platform
                    PostgreSQL Database
                           |
                           v
                    Vercel Deployment
```

---

## 🗄️ Database

EcoNova uses Supabase PostgreSQL for centralized data management.

The prototype includes database tables for:

- Users
- Civic and environmental reports
- Cleaning drives
- Drive proposals
- Volunteer participation
- Donations
- Transactions
- Feedback
- Report voting

The database supports the platform's unified user and activity management system.

---

## 🚀 Live Prototype

**Live Application:**  
https://swachha-city.vercel.app

**GitHub Repository:**  
[Add your public GitHub repository URL here]

---

## ⚙️ Local Installation & Setup

### Prerequisites

- Python 3.10 or later
- Git
- A Supabase project
- A configured environment for Flask

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SwachhaCity
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=your_supabase_database_url
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
FLASK_SECRET_KEY=your_secure_random_secret
```

Never commit `.env` files, database credentials, or secret keys to GitHub.

### 5. Run the application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

*Note: Local execution also requires the project's other configured dependencies and services to be available.*

---

## 🔐 Authentication Configuration

EcoNova uses Supabase Authentication.

For Google OAuth:

1. Configure a Google OAuth client in Google Cloud Console.
2. Enable Google authentication in Supabase.
3. Add the Supabase authentication callback URL to Google Cloud.
4. Configure EcoNova's callback URL in Supabase's allowed redirect URLs.
5. Configure the required environment variables in the deployment environment.

The current prototype uses selected test accounts while authentication and new-user registration are being validated.

---

## 🎯 Project Objectives

- Improve citizen participation in civic governance.
- Make civic issue reporting more accessible.
- Promote environmental awareness and responsibility.
- Encourage volunteering and community-driven initiatives.
- Improve transparency in issue tracking.
- Connect citizens and administrators through a centralized platform.

---

## 🔮 Future Scope

- AI-powered civic issue classification and prioritization.
- Advanced air quality prediction and analytics.
- Real-time civic issue monitoring.
- Improved authority-side dashboards and reporting.
- Expanded public authentication and onboarding.
- Smart notifications and automated updates.
- Integration with civic authorities and municipal systems.
- Advanced geospatial visualization and analytics.

---

## 👥 Team

**Project:** EcoNova  
**Event:** Incursion 2027 – 24-Hour National Level Hackathon  
**Round:** 2 – Working Prototype Submission

Add your team members' names and contributions here.

---

## 🌱 Our Vision

We believe that cleaner and smarter cities cannot be built by authorities alone.

They require informed citizens, transparent systems, and collective responsibility.

EcoNova aims to turn individual concerns into coordinated action and everyday responsibility into lasting community impact.

**Report. Participate. Transform.**

*Together, let's build a cleaner and smarter tomorrow.* 🌍

---

© 2026 EcoNova – Developed for Incursion 2027.