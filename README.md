# Email Automation Setup

This program automatically sends a cleaning request email to your apartment manager. It can be configured for biweekly schedules or frequent testing.

## 1. Setup Credentials
1.  **Get a Google App Password** (required for Gmail):
    *   Go to [Google Account Security](https://myaccount.google.com/security).
    *   Turn on **2-Step Verification**.
    *   Search for **"App passwords"** -> Create new (Mail / Mac).
    *   Copy the 16-character code.

2.  **Configure `.env`**:
    *   Rename `.env.example` to `.env` in the `cleaning_scheduler` folder.
    *   Edit the file with your details:
        ```ini
        SENDER_EMAIL=emilychengyanxun@gmail.com
        SENDER_PASSWORD=your_16_char_app_password
        RECIPIENT_EMAIL=reims_residium@twentycampus.com
        
        # Mode: 'BIWEEKLY' (standard) or 'TEN_MINUTES' (testing/spamming)
        INTERVAL=BIWEEKLY
        
        # When do you want the cleaning to happen?
        CLEANING_WEEKDAY=Wednesday
        
        # How many days in advance to send? (e.g. 3 means send Sunday for Wednesday cleaning)
        DAYS_IN_ADVANCE=3
        
        # For BIWEEKLY: True for odd weeks (1, 3, 5...), False for even (2, 4...)
        CLEANING_ON_ODD_WEEKS=false
        ```

## 2. Install Dependencies
```bash
pip3 install -r requirements.txt
```

## 3. How it Works
*   **BIWEEKLY Mode**: The script checks if *today* is the correct day to send the email.
    *   Example: If `CLEANING_WEEKDAY=Wednesday` and `DAYS_IN_ADVANCE=3`, the script **must run on Sunday**.
    *   It also checks if the target Wednesday falls on an Even or Odd week number.
*   **TEN_MINUTES Mode**: The script sends an email *every time it runs*. You must configure the scheduler (Cron) to run it frequently.

## 4. Schedule with Crontab (Mac Automation)

Run `crontab -e` in Terminal and add one of the following lines:

### Option A: Standard Biweekly (Run Daily)
If you use `INTERVAL=BIWEEKLY`, run the script once a day (e.g., 9:00 AM). The script will decide if it should send or skip.
```bash
0 9 * * * cd "/Users/emilyguan/Documents/trae_projects/Emily Website/cleaning_scheduler" && /usr/bin/python3 send_cleaning_request.py >> cron.log 2>&1
```

### Option B: Every Ten Minutes
If you use `INTERVAL=TEN_MINUTES`, you must tell Cron to run every 10 minutes:
```bash
*/10 * * * * cd "/Users/emilyguan/Documents/trae_projects/Emily Website/cleaning_scheduler" && /usr/bin/python3 send_cleaning_request.py >> cron.log 2>&1
```

## 5. Checking Logs
Check `cron.log` to see if emails were sent or skipped:
```bash
cat cron.log
```
