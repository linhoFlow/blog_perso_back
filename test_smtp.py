import smtplib
from app.config import Config
import os
from dotenv import load_dotenv

# Re-load dotenv just in case
load_dotenv()

def test_smtp():
    try:
        print(f"Connecting to smtp.gmail.com:587...")
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.set_debuglevel(1)
        server.starttls()
        print(f"Logging in as {os.getenv('SMTP_USER')}...")
        server.login(os.getenv('SMTP_USER'), os.getenv('SMTP_PASS'))
        print("Login successful!")
        server.quit()
    except Exception as e:
        print(f"SMTP Test Failed: {str(e)}")

if __name__ == "__main__":
    test_smtp()
