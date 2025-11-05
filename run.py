# run.py
"""
Entry point for AetherMed V1
- Starts FastAPI dashboard
- Can trigger background follow-up processor
"""

import uvicorn
from followup.followup import process_pending_followups

if __name__ == "__main__":
    # Optionally process pending follow-ups on start
    print("Processing pending follow-ups...")
    process_pending_followups()

    # Start FastAPI dashboard
    uvicorn.run(
        "dashboard.app:app",  # path to FastAPI app
        host="127.0.0.1",
        port=8000,
        reload=True
    )
