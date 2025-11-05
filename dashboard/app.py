
from fastapi import FastAPI, Form, File, UploadFile
from intake.upload import save_report
from fastapi import FastAPI, Request   

from fastapi.responses import HTMLResponse, JSONResponse  


from ocr.ocr import run_ocr
import json
import os
from datetime import datetime

from fastapi.staticfiles import StaticFiles    #fastpi.staticfiles is  a module provided by fastapi 
#it is a class that knows how to serve files from your folder directly to your server 

from fastapi.middleware.cors import CORSMiddleware    
#  - CORS = Cross-Origin Resource Sharing.
# - Browsers enforce a same-origin policy: a web page can normally only make requests back to the same domain it came from.
# frontend runs at 3000 fastapi runs at 8000 even though it is local host host but ports are different without CORS the browser blocks the frontend request to connect to the backend

from fastapi.templating import Jinja2Templates   #this imports a class that integrates the jinja with fastApi
from database import get_db # SELF EXPLANATORY

app = FastAPI(title="AetherMed V1 Dashboard") # app initialisation

# Serve static files from frontend folder
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Enable CORS
app.add_middleware(    #Adds a middleware layer to our app. Middleware is code that runs before and after every request, modifying it or the response.
    CORSMiddleware,    #the specific middle ware that handles CORS
    allow_origins=["*"],      # "*" means allow requests from any domain. it is great for development.
                             #in production we would usually rpelace * with our actual frontend domains eg "https:\\aethermed.com"
    allow_methods=["*"],    # allows all HTTP methods (put,post,get,delete). we can restrict it if we want tighter control.
    allow_headers=["*"],    #allows any custom headers (like authorisation, content-type). it can also be restricted.
)

# Jinja2 template loader from frontend folder
templates = Jinja2Templates(directory="frontend")

# Homepage (Dashboard)
@app.get("/", response_class=HTMLResponse)  
def dashboard(request: Request):       
    with get_db() as conn:  
                           
        cursor = conn.cursor()   
        cursor.execute("SELECT * FROM patients ORDER BY id DESC") 
        patients_list = cursor.fetchall()       
                                                  
        cursor.execute("""                       
            SELECT f.id, f.patient_id, f.followup_date, f.status, p.name
            FROM followups f
            JOIN patients p ON f.patient_id = p.id
            ORDER BY f.followup_date ASC
        """)                                       #runs a JOIN query
                                               #Gets followup deatails
                                               # joins with patients table to also fetch the patient's name
                                               #  orders by Earliest first  
        followups_list = cursor.fetchall()
                                               # followups_list : now holds all followup rcords with patient names  

        return templates.TemplateResponse(  #tells FastAPI: “Render this HTML template with the given context and return it as an HTTP response.”
        
    "dashboard.html",
    {
        "request": request,
        "patients": patients_list,
        "followups": followups_list,
        "appointments": [],    # temp safe
        "stats": {
            "total": 1,
            "delta_total": 0,
            "pending": 1,
            "delta_pending": 0,
            "critical": 0,
            "delta_critical": 0,
            "monthly": 1,
            "delta_monthly": 0
        }
    }
)



# Patients

@app.get("/patients", response_class=HTMLResponse)
def get_patients():
    with get_db() as conn:                   # this portion is self explanatory as above 
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients ORDER BY id DESC")
        rows = cursor.fetchall()

    html = "<h3>Patients</h3><ul>"    # AN HTML string that will be sent to browser as HTML
    for r in rows:                   # looping through patients
        html += f"<li>{r['name']}</li>"   #For each row, it appends a new <li> (list item) with the patient’s name
                                             #assumes our DB cursor returns rows as dict‑like objects (so we can access by column name).
    html += "</ul>"                 #Closes the unordered list
    return html         #Sends the final HTML string back as the response.
                          #Because the route decorator had response_class = HTMl response , FastAPI wraps this string in an HTML response to the browser.

# -------------------------
# Follow-ups
# -------------------------
@app.get("/followups", response_class=HTMLResponse)
def get_followups():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT f.id, f.patient_id, f.followup_date, f.status, p.name
            FROM followups f
            JOIN patients p ON f.patient_id = p.id
            ORDER BY f.followup_date ASC
        """)
        rows = cursor.fetchall()                             #SELF EXPLANATORY AS ABOVE

    html = "<h3>Follow-ups</h3><ul>"
    for r in rows:
        html += f"<li>{r['name']} - {r['status']}</li>"
    html += "</ul>"
    return html

# -------------------------
# Properly Followed Patients
# -------------------------
@app.get("/followed_patients", response_class=HTMLResponse)
def get_followed_patients():
    with get_db() as conn:
        cursor = conn.cursor()                              #SELF EXPLANATORY AS ABOVE
        cursor.execute("""
            SELECT DISTINCT p.id, p.name
            FROM followups f
            JOIN patients p ON f.patient_id = p.id
            WHERE f.status = 'Done'
            ORDER BY p.name ASC
        """)
        rows = cursor.fetchall()

    html = "<ul>"
    for r in rows:
        html += f"<li>{r['name']}</li>"
    html += "</ul>"
    return html

# -------------------------
# Add new follow-up
# -------------------------
@app.post("/add_followup")                  
async def add_followup(req: Request):      
    data = await req.json()                  
    patient_id = data.get("patient_id")
    followup_date = data.get("followup_date")           

    if not patient_id or not followup_date:                   
        return JSONResponse({"success": False, "message": "Missing data"})

    with get_db() as conn:
        cursor = conn.cursor()                   
        cursor.execute(
            "INSERT INTO followups (patient_id, followup_date, status) VALUES (?, ?, ?)",
            (patient_id, followup_date, "Pending")
        )
        conn.commit()

    return JSONResponse({"success": True})          

# -------------------------
# Update follow-up status
# -------------------------
@app.post("/update_followup_status/{followup_id}")
async def update_followup_status(followup_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        # Mark followup as done
        cursor.execute("UPDATE followups SET status='Done' WHERE id=?", (followup_id,))   # SELF EXPLANATORY
        # Also mark the related patient as Followed
        cursor.execute("""
            UPDATE patients
            SET status='Followed'           
            WHERE id = (SELECT patient_id FROM followups WHERE id=?)
        """, (followup_id,))
        conn.commit()
    return {"success": True}

@app.get("/get_followed_patients")
async def get_followed_patients():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM patients WHERE status='Followed'") 
        rows = cursor.fetchall()
    return [{"id": r[0], "name": r[1]} for r in rows] # coverts each row into a dictionary. returns a ist of these dictionaries as JSON

# Intake Form Endpoint
from fastapi import Form

@app.post("/intake")
async def intake_form(
    name: str = Form(...),
    mobile: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    clinic_id: str = Form(...),
    reports: list[UploadFile] = File(None)
):
    from intake.upload import save_report
    import os

    # 1. Create new patient
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patients (name, mobile, age, gender, clinic_id, status) VALUES (?, ?, ?, ?, ?, ?)",
            (name, mobile, age, gender, clinic_id, "New")
        )
        patient_id = cursor.lastrowid
        conn.commit()

    # 2. Save uploaded reports (if any)
    if reports:
        os.makedirs("reports", exist_ok=True)
        for file in reports:
            temp_path = f"temp_{file.filename}"
            with open(temp_path, "wb") as f:
                f.write(await file.read())
            save_report(patient_id, clinic_id, temp_path)

    return {"message": "Patient and reports saved successfully"}

# Upload Report with OCR
os.environ["PATH"] += os.pathsep + r"C:\poppler\bin"  # Ensure poppler path is in environment

@app.post("/upload_report_with_ocr")
async def upload_report_with_ocr(patient_id: int, clinic_id: int, file: UploadFile = File(...)):
    clinic_folder = f"reports/{clinic_id}"
    os.makedirs(clinic_folder, exist_ok=True)

    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    full_path = os.path.join(clinic_folder, filename)

    with open(full_path, "wb") as f:
        f.write(await file.read())

    data = run_ocr(full_path)  # dict

    # store only file reference in DB
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO reports(patient_id, file_path) VALUES (?, ?)
        """, (patient_id, full_path))
        conn.commit()

    return {"success": True, "file": filename, "patient_id": patient_id, "ocr": data}


@app.get("/get_summary/{patient_id}")
async def get_summary(patient_id: int):
    # we will just re-run OCR on latest file (MVP style)
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT file_path FROM reports WHERE patient_id=? ORDER BY created_at DESC LIMIT 1
        """, (patient_id,))
        row = cursor.fetchone()

    if not row:
        return {"success": False, "message": "No reports found"}

    data = run_ocr(row[0])
    return {"success": True, "summary": data}
