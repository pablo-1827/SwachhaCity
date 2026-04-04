# Swachha City Backend - Authentication API Documentation

## Overview
This document describes the backend authentication API for Swachha City.

## Base URL
```
http://localhost:5000/api/auth
```

## Environment Setup
1. Copy `.env.example` to `.env`
2. Configure the following in `.env`:
   - Database connection details
   - JWT secret key
   - Email credentials (Gmail recommended)
   - SMTP settings

### Gmail Setup for Email Verification
1. Enable 2-Factor Authentication on your Google Account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Use the app password in `SENDER_PASSWORD` variable

## API Endpoints

### 1. Request OTP for Sign-Up
**Endpoint:** `POST /api/auth/request-otp`

**Description:** Request an OTP to be sent to the user's email for verification during sign-up.

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Success Response (200):**
```json
{
  "message": "OTP sent successfully",
  "expires_in_minutes": 10
}
```

**Error Responses:**
- 400: Invalid email format or missing email
- 409: Email already registered
- 429: OTP request throttled (too many requests)
- 500: Failed to send email

**Notes:**
- OTP is valid for 10 minutes
- Rate limited to prevent spam (1 OTP per minute per email)

---

### 2. Sign Up (Register)
**Endpoint:** `POST /api/auth/signup`

**Description:** Register a new user with email verification using OTP.

**Request Body:**
```json
{
  "full_name": "John Doe",
  "username": "john_doe",
  "mobile_number": "9876543210",
  "email": "john@example.com",
  "password": "SecurePassword123",
  "otp": "123456"
}
```

**Request Body Requirements:**
- `full_name`: String, minimum 2 characters
- `username`: String, 3-20 characters (alphanumeric and underscore only, must be unique)
- `mobile_number`: String, exactly 10 digits (must be unique)
- `email`: Valid email format (must be unique)
- `password`: String, minimum 6 characters
- `otp`: 6-digit OTP received via email

**Success Response (201):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "mobile_number": "9876543210",
    "email_verified": true,
    "is_active": true,
    "created_at": "2024-04-04T12:30:00",
    "updated_at": "2024-04-04T12:30:00"
  }
}
```

**Error Responses:**
- 400: Missing fields, invalid format, or invalid OTP
- 409: Username, email, or mobile number already exists
- 500: Server error

**Flow:**
1. User requests OTP via `/request-otp`
2. User receives OTP via email
3. User provides OTP along with registration details
4. System verifies OTP and creates user account
5. Confirmation email is sent

---

### 3. Login
**Endpoint:** `POST /api/auth/login`

**Description:** Authenticate user and receive JWT tokens.

**Request Body:**
```json
{
  "login": "john_doe",
  "password": "SecurePassword123"
}
```

**Alternative (using email):**
```json
{
  "login": "john@example.com",
  "password": "SecurePassword123"
}
```

**Request Body Requirements:**
- `login`: Username or email address
- `password`: User's password

**Success Response (200):**
```json
{
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "mobile_number": "9876543210",
    "email_verified": true,
    "is_active": true,
    "created_at": "2024-04-04T12:30:00",
    "updated_at": "2024-04-04T12:30:00"
  }
}
```

**Error Responses:**
- 400: Missing login or password
- 401: Invalid credentials
- 403: Email not verified or account disabled
- 500: Server error

**Token Usage:**
- `access_token`: Use in `Authorization: Bearer <token>` header for API requests (expires in 1 hour)
- `refresh_token`: Use to get new access token (expires in 30 days)

---

### 4. Refresh Access Token
**Endpoint:** `POST /api/auth/refresh`

**Description:** Get a new access token using the refresh token.

**Headers:**
```
Authorization: Bearer <refresh_token>
```

**Success Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Error Responses:**
- 401: Invalid or expired refresh token
- 403: Account disabled
- 404: User not found

---

### 5. Logout
**Endpoint:** `POST /api/auth/logout`

**Description:** Logout user (client-side token removal).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "message": "Logout successful"
}
```

**Error Responses:**
- 401: Invalid or missing access token

---

## Protected Endpoints

### Get User Profile
**Endpoint:** `GET /api/profile`

**Description:** Get current authenticated user's profile.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "mobile_number": "9876543210",
  "email_verified": true,
  "is_active": true,
  "created_at": "2024-04-04T12:30:00",
  "updated_at": "2024-04-04T12:30:00"
}
```

**Error Responses:**
- 401: Invalid or missing access token
- 404: User not found

---

### Protected Home Page
**Endpoint:** `GET /api/home`

**Description:** Get authenticated home page.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "message": "Welcome, John Doe!",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "mobile_number": "9876543210",
    "email_verified": true,
    "is_active": true,
    "created_at": "2024-04-04T12:30:00",
    "updated_at": "2024-04-04T12:30:00"
  }
}
```

---

## Database Schema

### Users Table
```sql
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(80) UNIQUE NOT NULL,
  email VARCHAR(120) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(120) NOT NULL,
  mobile_number VARCHAR(20) UNIQUE NOT NULL,
  email_verified BOOLEAN DEFAULT FALSE,
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### Email OTPs Table
```sql
CREATE TABLE email_otps (
  id INT PRIMARY KEY AUTO_INCREMENT,
  email VARCHAR(120) NOT NULL INDEX,
  otp VARCHAR(6) NOT NULL,
  is_used BOOLEAN DEFAULT FALSE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  expires_at DATETIME NOT NULL
);
```

---

## Security Features

1. **Password Hashing**: Passwords are hashed using werkzeug.security
2. **JWT Authentication**: Token-based authentication with expiry
3. **Email Verification**: OTP-based email verification required before login
4. **Input Validation**: All inputs are validated for format and length
5. **Unique Constraints**: Username, email, and mobile number must be unique
6. **Rate Limiting**: OTP requests are throttled to 1 per minute per email

---

## Common Use Cases

### Complete Sign-Up Flow
```python
# 1. Request OTP
POST /api/auth/request-otp
{
  "email": "user@example.com"
}

# 2. User receives OTP via email, then sign up
POST /api/auth/signup
{
  "full_name": "User Name",
  "username": "username",
  "mobile_number": "9876543210",
  "email": "user@example.com",
  "password": "password123",
  "otp": "123456"
}

# 3. Receive access and refresh tokens
# 4. Use access token for authenticated requests
GET /api/profile
Headers: Authorization: Bearer <access_token>
```

### Login and Access Protected Resources
```python
# 1. Login
POST /api/auth/login
{
  "login": "username",
  "password": "password123"
}

# 2. Receive tokens
# 3. Use access token
GET /api/profile
Headers: Authorization: Bearer <access_token>

# 4. When access token expires, refresh it
POST /api/auth/refresh
Headers: Authorization: Bearer <refresh_token>
```

---

## Error Handling

All errors follow this format:
```json
{
  "message": "Error description"
}
```

HTTP Status Codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 409: Conflict
- 429: Too Many Requests
- 500: Internal Server Error

---

## Installation & Running

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env file from .env.example
cp .env.example .env

# 3. Configure .env with your database and email settings

# 4. Run the application
python app.py

# The API will be available at http://localhost:5000
```

---

## Requirements

```
flask==2.3.0
flask-sqlalchemy==3.0.0
flask-jwt-extended==4.4.0
flask-cors==3.0.0
python-dotenv==1.0.0
pymysql==1.0.0
```

---
