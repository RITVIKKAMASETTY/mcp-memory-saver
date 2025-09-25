from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import get_db, engine, Base
from .schemas import *
from .services import ProjectService
from typing import List
import uuid
import asyncio

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MCP Memory Server", version="1.0.0")

# FastAPI Routes (for direct API access if needed)
@app.post("/api/create_project", response_model=ProjectResponse)
async def create_project(project_data: ProjectCreate, db: Session = Depends(get_db)):
    """API: Create new project memory container"""
    existing = ProjectService.get_project_by_name(db, project_data.name)
    if existing:
        raise HTTPException(status_code=400, detail=f"Project '{project_data.name}' already exists")
    
    project = ProjectService.create_project(db, project_data)
    return project

@app.post("/api/save_project_detail")
async def save_project_detail(
    project_name: str, 
    detail_data: ProjectDetailCreate, 
    db: Session = Depends(get_db)
):
    """API: Save detail/memory to project"""
    project = ProjectService.get_project_by_name(db, project_name)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project '{project_name}' not found")
    
    detail = ProjectService.save_project_detail(db, project.id, detail_data)
    return {"message": "Detail saved successfully", "detail_id": detail.id}

@app.get("/api/fetch_project_memory/{project_name}", response_model=ProjectResponse)
async def fetch_project_memory(project_name: str, db: Session = Depends(get_db)):
    """API: Fetch complete project memory"""
    project = ProjectService.get_project_by_name(db, project_name)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project '{project_name}' not found")
    
    return project

@app.post("/api/suggest_projects", response_model=List[ProjectSuggestion])
async def suggest_projects(query: str, db: Session = Depends(get_db)):
    """API: Smart project matching and suggestions"""
    suggestions = ProjectService.suggest_projects(db, query)
    return suggestions

@app.get("/api/list_projects", response_model=List[ProjectResponse])
async def list_all_projects(db: Session = Depends(get_db)):
    """API: List all projects"""
    projects = db.query(Project).all()
    return projects

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "MCP Memory Server"}

# MCP Server Mode
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "mcp":
        # Run as MCP Server
        from mcp_server import run_mcp_server
        asyncio.run(run_mcp_server())
    else:
        # Run as FastAPI server
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=8000)
