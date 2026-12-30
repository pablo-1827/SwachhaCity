# EcoNova (SwachhaCity)

## Supabase Authentication & PostgreSQL Integration

EcoNova integrates Supabase PostgreSQL for cloud database management and Supabase Auth (Email OTP) for secure user authentication while retaining SQLite for local offline development.

### Required Environment Variables
To enable Supabase integration and real Email OTP authentication, configure the following environment variables (never expose service-role keys or passwords in code):

- `DATABASE_URL`: PostgreSQL connection string (Supabase)
- `SUPABASE_URL`: Supabase project URL (e.g. `https://your-project.supabase.co`)
- `SUPABASE_ANON_KEY`: Supabase publishable / anon public key
- `FLASK_SECRET_KEY`: Flask secure session key

### Setup & Local Development
1. Install dependencies:
   ```powershell
   pip install -r SwachhaCity/requirements.txt
   ```
2. Run the Flask application:
   ```powershell
   python SwachhaCity/app.py
   ```

### Authentication Workflow
- **Password Login**: Traditional password-based login against local/cloud users table.
- **Supabase Email OTP**: Users enter their email address on the login page, request an OTP from Supabase, receive the 6-digit numeric OTP via Supabase Auth email, verify it, and securely log in with automatic EcoNova user profile linking.

