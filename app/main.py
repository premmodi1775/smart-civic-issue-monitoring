from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy import func
from datetime import datetime
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.database import engine, Base, SessionLocal
from app import models
from app.schemas import IssueCreate, IssueResponse

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI application FIRST
app = FastAPI(
    title="Smart Civic Issue Monitoring",
    description="Backend API for managing civic issues",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/dashboard-page")
def dashboard_page():
    return FileResponse("static/index.html")


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Home page
@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Civic Issue Monitoring!",
        "status": "Backend is running successfully"
    }


# About page
@app.get("/about")
def about():
    return {
        "project": "Smart Civic Issue Monitoring",
        "developer_role": "Python Backend Developer"
    }


# Automatic department assignment
def assign_department(category: str):
    departments = {
        "garbage": "Garbage Department",
        "road damage": "Road Maintenance Department",
        "water leakage": "Water Supply Department"
    }

    return departments.get(
        category.lower(),
        "General Department"
    )


# Register complaint
@app.post("/issues", response_model=IssueResponse)
def create_issue(issue: IssueCreate, db: Session = Depends(get_db)):

    existing_issue = db.query(models.Issue).filter(
        models.Issue.category == issue.category,
        models.Issue.location == issue.location
    ).first()

    if existing_issue:
        print("Possible duplicate complaint detected!")

    department = assign_department(issue.category)

    new_issue = models.Issue(
        title=issue.title,
        description=issue.description,
        category=issue.category,
        location=issue.location,
        latitude=issue.latitude,
        longitude=issue.longitude,
        department=department,
        created_at=datetime.now(),
        resolved_at=None
    )

    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)

    return new_issue


# View all complaints
@app.get("/issues", response_model=list[IssueResponse])
def get_issues(db: Session = Depends(get_db)):

    return db.query(models.Issue).all()


# Update complaint status
@app.put("/issues/{issue_id}/status")
def update_status(
    issue_id: int,
    new_status: str,
    db: Session = Depends(get_db)
):

    issue = db.query(models.Issue).filter(
        models.Issue.id == issue_id
    ).first()

    if not issue:
        return {"message": "Issue not found"}

    allowed_statuses = [
        "To Do",
        "In Progress",
        "Review",
        "Done"
    ]

    if new_status not in allowed_statuses:
        return {"message": "Invalid status"}

    issue.status = new_status

    if new_status == "Done":
        issue.resolved_at = datetime.now()

    db.commit()
    db.refresh(issue)

    return {
        "message": "Status updated successfully",
        "issue_id": issue.id,
        "status": issue.status,
        "resolved_at": issue.resolved_at
    }
    
@app.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):

    total_issues = db.query(models.Issue).count()

    pending_issues = db.query(models.Issue).filter(
        models.Issue.status == "To Do"
    ).count()

    in_progress_issues = db.query(models.Issue).filter(
        models.Issue.status == "In Progress"
    ).count()

    resolved_issues = db.query(models.Issue).filter(
        models.Issue.status == "Done"
    ).count()

    # Calculate average resolution time
    resolved_with_dates = db.query(models.Issue).filter(
        models.Issue.resolved_at.isnot(None),
        models.Issue.created_at.isnot(None)
    ).all()

    resolution_times = [
        (item.resolved_at - item.created_at).total_seconds() / 3600
        for item in resolved_with_dates
    ]

    average_resolution_hours = (
        round(sum(resolution_times) / len(resolution_times), 2)
        if resolution_times else None
    )
    
    department_stats = db.query(
        models.Issue.department,
        db.query(models.Issue).filter(
            models.Issue.department == models.Issue.department,
            models.Issue.status == "Done"
        ).count()
    ).all()
    
    department_stats = db.query(
        models.Issue.department,
        func.count(models.Issue.id).label("total"),
        func.sum(
            func.iif(models.Issue.status == "Done", 1, 0)
        ).label("resolved")
    ).group_by(models.Issue.department).all()

    return {
        "total_issues": total_issues,
        "pending_issues": pending_issues,
        "in_progress_issues": in_progress_issues,
        "resolved_issues": resolved_issues,
        "average_resolution_hours": average_resolution_hours,

        "department_performance": [
            {
                "department": row[0],
                "total_complaints": row[1],
                "resolved_complaints": row[2]
            }
            for row in department_stats
        ]
    }