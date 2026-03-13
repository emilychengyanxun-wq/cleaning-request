import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import datetime
import os
import sys

# Load .env file manually
def load_env_file():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    env_path = os.path.join(script_dir, '.env')
    
    if not os.path.exists(env_path):
        print(f"Warning: .env file not found at {env_path}")
        return
    
    try:
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    # Remove quotes if present
                    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                        value = value[1:-1]
                    os.environ[key] = value
    except Exception as e:
        print(f"Error reading .env file: {e}")

load_env_file()

def get_ordinal_date_string(date_obj):
    """Returns a string like 'Wednesday, December 17th 2025'"""
    day = date_obj.day
    if 4 <= day <= 20 or 24 <= day <= 30:
        suffix = "th"
    else:
        suffix = ["st", "nd", "rd"][day % 10 - 1]
    
    return date_obj.strftime(f"%A, %B {day}{suffix} %Y")

def get_weekday_number(weekday_name):
    """Converts 'Monday' -> 0, 'Sunday' -> 6"""
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    try:
        return days.index(weekday_name.lower())
    except ValueError:
        return 2 # Default to Wednesday if invalid

def send_email():
    # 1. Load Configuration
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    recipient_email = os.getenv("RECIPIENT_EMAIL")
    
    interval = os.getenv("INTERVAL", "BIWEEKLY").upper()
    cleaning_weekday_str = os.getenv("CLEANING_WEEKDAY", "Wednesday")
    days_in_advance = int(os.getenv("DAYS_IN_ADVANCE", "3"))
    cleaning_on_odd_weeks = os.getenv("CLEANING_ON_ODD_WEEKS", "false").lower() == "true"

    if not all([sender_email, sender_password, recipient_email]):
        print("Error: Missing credentials in .env file.")
        return

    # 2. Determine Dates
    today = datetime.date.today()
    
    # Logic variables
    should_send = False
    cleaning_date = None
    
    if interval == "TEN_MINUTES":
        # In this mode, we assume the user wants to send NOW (controlled by cron frequency)
        # We pick the NEXT occurrence of the cleaning weekday for the email body
        should_send = True
        cleaning_weekday_num = get_weekday_number(cleaning_weekday_str)
        days_ahead = (cleaning_weekday_num - today.weekday() + 7) % 7
        if days_ahead == 0:
            days_ahead = 7 # Next week if today is the day
        cleaning_date = today + datetime.timedelta(days=days_ahead)
        print("Mode: TEN_MINUTES (Sending immediately)")

    else: # BIWEEKLY
        cleaning_weekday_num = get_weekday_number(cleaning_weekday_str)
        
        # Calculate the ideal send date relative to the cleaning date
        # Logic: We want to send IF (Today + Days_Advance) is a valid Cleaning Day
        
        # Predicted cleaning date if we send today
        potential_cleaning_date = today + datetime.timedelta(days=days_in_advance)
        
        # Check 1: Is the potential cleaning date the correct weekday?
        if potential_cleaning_date.weekday() == cleaning_weekday_num:
            # Check 2: Is it the correct biweekly cycle?
            week_num = potential_cleaning_date.isocalendar()[1]
            is_odd_week = (week_num % 2 != 0)
            
            if (is_odd_week and cleaning_on_odd_weeks) or (not is_odd_week and not cleaning_on_odd_weeks):
                should_send = True
                cleaning_date = potential_cleaning_date
            else:
                print(f"Skipping: Today matches the advance notice window, but the cleaning date ({potential_cleaning_date}) is not in the correct week cycle.")
        else:
            print(f"Skipping: Today is not {days_in_advance} days before a {cleaning_weekday_str}.")
            # Debug info
            target_send_day_num = (cleaning_weekday_num - days_in_advance) % 7
            days_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            print(f"To request a cleaning on {cleaning_weekday_str}, the script should run on {days_names[target_send_day_num]}.")

    if not should_send:
        return

    # 3. Construct Email
    date_str = get_ordinal_date_string(cleaning_date)
    subject = f"Cleaning Request for Apartment B121 - {date_str}"
    body = f"""Hi Apsara,

Please schedule a cleaning on {date_str}.

Thanks,
Emily"""

    print(f"Sending email for cleaning on: {date_str}...")

    # 4. Send Email
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = recipient_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    context = ssl.create_default_context()
    
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error sending email: {e}")

if __name__ == "__main__":
    send_email()
