import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

def send_otp_email(email, otp):
    """Send OTP to user's email"""
    try:
        # Email configuration
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        sender_email = os.getenv('SENDER_EMAIL')
        sender_password = os.getenv('SENDER_PASSWORD')

        if not sender_email or not sender_password:
            raise ValueError('Email configuration not set in environment variables')

        # Create message
        message = MIMEMultipart('alternative')
        message['Subject'] = 'Swachha City - Email Verification OTP'
        message['From'] = sender_email
        message['To'] = email

        # HTML email body
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #333;">Welcome to Swachha City!</h2>
                    <p style="color: #666;">Your email verification code is:</p>
                    <div style="background-color: #f0f0f0; padding: 20px; text-align: center; border-radius: 5px; margin: 20px 0;">
                        <h1 style="color: #007bff; letter-spacing: 2px; margin: 0;">{otp}</h1>
                    </div>
                    <p style="color: #666;">This OTP is valid for 10 minutes.</p>
                    <p style="color: #999; font-size: 12px;">If you didn't request this, please ignore this email.</p>
                </div>
            </body>
        </html>
        """

        part = MIMEText(html, 'html')
        message.attach(part)

        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, message.as_string())

        return True

    except Exception as e:
        print(f'Error sending email: {str(e)}')
        return False


def send_welcome_email(email, full_name):
    """Send welcome email after successful registration"""
    try:
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        sender_email = os.getenv('SENDER_EMAIL')
        sender_password = os.getenv('SENDER_PASSWORD')

        if not sender_email or not sender_password:
            return False

        message = MIMEMultipart('alternative')
        message['Subject'] = 'Welcome to Swachha City!'
        message['From'] = sender_email
        message['To'] = email

        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #333;">Welcome to Swachha City, {full_name}!</h2>
                    <p style="color: #666;">Your account has been successfully created and verified.</p>
                    <p style="color: #666;">You can now login and start exploring our platform.</p>
                    <p style="color: #999; font-size: 12px;">Thank you for joining us!</p>
                </div>
            </body>
        </html>
        """

        part = MIMEText(html, 'html')
        message.attach(part)

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, message.as_string())

        return True

    except Exception as e:
        print(f'Error sending welcome email: {str(e)}')
        return False
