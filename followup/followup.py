from datetime import datetime, timedelta #used to  calculate dates
from database import get_db    #database connection

DEFAULT_FOLLOWUP_DAYS = 30      #if no date provided, take default as 30 days

def schedule_followup(patient_id, days=None): #function to create a new followup
    """
    Schedule a follow-up for a patient.
    Returns the follow-up ID.
    """
    followup_date = datetime.utcnow() + timedelta(days=days or DEFAULT_FOLLOWUP_DAYS)  # calculates the followup date wrt current UTc time

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO followups (patient_id, followup_date, status)
            VALUES (?, ?, ?)
            """,
            (patient_id, followup_date.strftime("%Y-%m-%d"), "pending"),
        )                                                         #adds new row in followup table and sets followup status as pending
        followup_id = cursor.lastrowid          #gets the id of the newly created followup
    return followup_id


def mark_followup_done(followup_id):# function to mark followup as completed
    with get_db() as conn:
        cursor = conn.cursor()          # updates the row with followup id and sets status as done
        cursor.execute(
            "UPDATE followups SET status = ? WHERE id = ?",
            ("done", followup_id),
        )


def get_pending_followups():     #Find all follow-ups that are pending and due today or earlier.
    """
    Return all pending follow-ups <= today, including patient info.
    """
    today = datetime.utcnow().strftime("%Y-%m-%d")  # gives today's date in yyyy-mm-dd format
    with get_db() as conn:
        cursor = conn.cursor()     #joins the patients table with the followups table 
        cursor.execute(
            """
            SELECT f.id AS followup_id, f.patient_id, f.followup_date, p.name, p.mobile
            FROM followups f
            JOIN patients p ON f.patient_id = p.id
            WHERE f.status = ? AND f.followup_date <= ?
            """,
            ("pending", today),              
        )                               #filters only status = pending and where followup date is less than today
        return cursor.fetchall()


def notify_followup(followup):                # takes one followup record and prints reminder message with patient name mobile number and followup date
    print(f"[Follow-up Reminder] Patient: {followup['name']} | Mobile: {followup['mobile']} | Follow-up Date: {followup['followup_date']}")


def process_pending_followups():             
    pending = get_pending_followups()
    for f in pending:                              #loops through each pending followup and calls notify_followup() to print reminders
        notify_followup(f)
