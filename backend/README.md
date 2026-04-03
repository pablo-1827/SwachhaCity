# Swachha City Backend - Home Page & Authentication

A Flask-based backend API with JWT authentication and MySQL database.

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Environment Variables
Copy `.env.example` to `.env` and update with your credentials:
```bash
cp .env.example .env
```

### 3. Create MySQL Database
```sql
CREATE DATABASE swachhacity;
```

### 4. Run the Application
```bash
python app.py
```

The server will start at `http://localhost:5000`

---

## API Endpoints

### Public Endpoints

**Home (Get API Info)**
- `GET /` - Returns API info and available endpoints

### Authentication Endpoints

**Register User**
- `POST /api/auth/register`
- Body: `{ "username": "john", "email": "john@example.com", "password": "pass123", "full_name": "John Doe" }`
- Returns: User object + tokens

**Login**
- `POST /api/auth/login`
- Body: `{ "username": "john", "password": "pass123" }`
- Returns: Access token, refresh token + user object

**Refresh Token**
- `POST /api/auth/refresh`
- Headers: `Authorization: Bearer <refresh_token>`
- Returns: New access token

**Logout**
- `POST /api/auth/logout`
- Headers: `Authorization: Bearer <access_token>`
- Returns: Logout message

### Protected Endpoints (Require JWT Token)

**Get Home Page**
- `GET /api/home`
- Headers: `Authorization: Bearer <access_token>`
- Returns: Welcome message + user data

**Get User Profile**
- `GET /api/profile`
- Headers: `Authorization: Bearer <access_token>`
- Returns: Current user data

---

## Project Structure

```
backend/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── models.py             # Database models
├── routes_auth.py        # Authentication routes
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

---

## Database Schema

### Users Table
- `id` (INT, Primary Key)
- `username` (VARCHAR, Unique)
- `email` (VARCHAR, Unique)
- `password_hash` (VARCHAR)
- `full_name` (VARCHAR)
- `is_active` (BOOLEAN)
- `created_at` (DATETIME)
- `updated_at` (DATETIME)

---

## Authentication Flow

1. User registers with credentials
2. User logs in and receives `access_token` (1 hour) and `refresh_token` (30 days)
3. Include `Authorization: Bearer <access_token>` in headers for protected routes
4. When token expires, use `refresh_token` to get a new `access_token`
5. On logout, client removes the token

---

## Next Steps

Tell me what features you'd like to add:
- User profile updates
- Email verification
- Password reset
- Role-based access control (RBAC)
- Other features?
