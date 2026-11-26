
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import IncidentDB, UserDB
from schemas import Incident, IncidentCreate, IncidentUpdate
from auth import router as auth_router, get_current_user, require_role


app = FastAPI()

app.include_router(auth_router)


# Incident lifecycle rules
allowed_transitions = {
    "open": ["in_progress"],
    "in_progress": ["resolved"],
    "resolved": ["closed"],
    "closed": []
}


# Home endpoint
@app.get("/")
def home():
    return {"message": "IncidentFlow API is running"}


# Get all incidents
@app.get("/incidents/", response_model=list[Incident])
def get_incidents(
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    incidents = db.query(IncidentDB).all()
    return incidents


# Get one incident
@app.get("/incidents/{incident_id}", response_model=Incident)
def get_incident(
    incident_id: int,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    incident = db.query(IncidentDB).filter(
        IncidentDB.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident


# Create incident
@app.post(
    "/incidents/",
    response_model=Incident,
    status_code=201
)
def create_incident(
    incident: IncidentCreate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_incident = IncidentDB(
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status="open"
    )

    db.add(new_incident)
    db.commit()
    db.refresh(new_incident)

    return new_incident


# Update incident using PATCH
@app.patch(
    "/incidents/{incident_id}",
    response_model=Incident
)
def update_incident(
    incident_id: int,
    updated_incident: IncidentUpdate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    incident = db.query(IncidentDB).filter(
        IncidentDB.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    update_data = updated_incident.model_dump(
        exclude_unset=True
    )

    # Validate incident status transition
    if "status" in update_data:
        new_status = update_data["status"]

        if new_status not in allowed_transitions.get(
            incident.status, []
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Cannot change status from "
                    f"{incident.status} to {new_status}"
                )
            )

    # Apply the requested updates
    for field, value in update_data.items():
        setattr(incident, field, value)

    db.commit()
    db.refresh(incident)

    return incident


# Delete incident (Admin only)
@app.delete(
    "/incidents/{incident_id}",
    response_model=Incident
)
def delete_incident(
    incident_id: int,
    current_user: UserDB = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    incident = db.query(IncidentDB).filter(
        IncidentDB.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    db.delete(incident)
    db.commit()

    return incident


