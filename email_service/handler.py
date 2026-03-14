import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(event, context):

    body = json.loads(event["body"])

    action = body.get("action")

    # Gmail configuration
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 587
    EMAIL_ADDRESS = "bahirsanket9@gmail.com"
    EMAIL_PASSWORD = "cwqm eyja jezd zwre"


    def connect_smtp():
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        return server


    def format_time(t):
        if not t:
            return ""
        s = str(t)
        if len(s) >= 5 and s.count(":") >= 2:
            return s[:5]
        return s


    def send_html_email(to_email, subject, html_content):

        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(html_content, "html"))

        server = connect_smtp()
        server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
        server.quit()


    # =========================
    # SIGNUP WELCOME EMAIL
    # =========================

    if action == "SIGNUP_WELCOME":

        email = body.get("email")
        name = body.get("name", "User")

        html_message = f"""
        <html>
        <body style="font-family: Arial; background-color:#f4f6f9; padding:40px;">

        <div style="max-width:600px;margin:auto;background:white;border-radius:10px;padding:30px;box-shadow:0 0 10px rgba(0,0,0,0.1);">

        <h2 style="color:#2c7be5;">Welcome to Hospital Management System</h2>

        <p>Hello <b>{name}</b>,</p>

        <p>
        Thank you for registering with our Hospital Management System.
        You can now book appointments with doctors and manage your healthcare easily.
        </p>

        <hr>

        <p style="color:gray;font-size:14px;">
        HMS Team
        </p>

        </div>

        </body>
        </html>
        """

        send_html_email(email, "Welcome to HMS", html_message)

        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Welcome email sent"})
        }


    # =========================
    # BOOKING CONFIRMATION
    # =========================

    elif action == "BOOKING_CONFIRMATION":

        patient_email = body.get("patient_email")
        doctor_email = body.get("doctor_email")

        patient_name = body.get("patient_name", "Patient")
        doctor_name = body.get("doctor_name", "Doctor")

        date = body.get("date")
        start_time = format_time(body.get("start_time"))
        end_time = format_time(body.get("end_time"))

        if not patient_email or not doctor_email:
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "patient_email and doctor_email required"})
            }


        # =========================
        # PATIENT EMAIL TEMPLATE
        # =========================

        patient_html = f"""
        <html>
        <body style="font-family: Arial; background:#f4f6f9; padding:40px;">

        <div style="max-width:600px;margin:auto;background:white;border-radius:10px;padding:30px;box-shadow:0 0 10px rgba(0,0,0,0.1);">

        <h2 style="color:#28a745;">Appointment Confirmed</h2>

        <p>Hello <b>{patient_name}</b>,</p>

        <p>Your appointment has been successfully booked.</p>

        <table style="width:100%;border-collapse:collapse;margin-top:20px;">
        <tr>
        <td style="padding:8px;"><b>Doctor</b></td>
        <td style="padding:8px;">Dr. {doctor_name}</td>
        </tr>

        <tr>
        <td style="padding:8px;"><b>Date</b></td>
        <td style="padding:8px;">{date}</td>
        </tr>

        <tr>
        <td style="padding:8px;"><b>Time</b></td>
        <td style="padding:8px;">{start_time} - {end_time}</td>
        </tr>
        </table>

        <p style="margin-top:20px;">
        Please arrive 10 minutes before your appointment.
        </p>

        </div>

        </body>
        </html>
        """


        # =========================
        # DOCTOR EMAIL TEMPLATE
        # =========================

        doctor_html = f"""
        <html>
        <body style="font-family: Arial; background:#f4f6f9; padding:40px;">

        <div style="max-width:600px;margin:auto;background:white;border-radius:10px;padding:30px;box-shadow:0 0 10px rgba(0,0,0,0.1);">

        <h2 style="color:#ff9800;">New Appointment Booked</h2>

        <p>Hello Dr. <b>{doctor_name}</b>,</p>

        <p>A new appointment has been scheduled.</p>

        <table style="width:100%;border-collapse:collapse;margin-top:20px;">
        <tr>
        <td style="padding:8px;"><b>Patient</b></td>
        <td style="padding:8px;">{patient_name}</td>
        </tr>

        <tr>
        <td style="padding:8px;"><b>Date</b></td>
        <td style="padding:8px;">{date}</td>
        </tr>

        <tr>
        <td style="padding:8px;"><b>Time</b></td>
        <td style="padding:8px;">{start_time} - {end_time}</td>
        </tr>
        </table>

        </div>

        </body>
        </html>
        """


        send_html_email(patient_email, "Appointment Confirmed", patient_html)
        send_html_email(doctor_email, "New Appointment Booked", doctor_html)

        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Booking emails sent successfully"})
        }


    return {
        "statusCode": 400,
        "body": json.dumps({"message": "Invalid action"})
    }