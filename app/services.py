# from sqlalchemy.orm import Session
# from sqlalchemy import or_, and_, func
# from database import Project, ProjectDetail
# from schemas import ProjectCreate, ProjectDetailCreate, ProjectSuggestion
# from typing import List, Optional
# import uuid

# class ProjectService:
#     @staticmethod
#     def create_project(db: Session, project_data: ProjectCreate) -> Project:
#         """Create a new project memory container"""
#         db_project = Project(
#             name=project_data.name,
#             description=project_data.description,
#             tags=project_data.tags or [],
#             tech_stack=project_data.tech_stack or []
#         )
#         db.add(db_project)
#         db.commit()
#         db.refresh(db_project)
#         return db_project
    
#     @staticmethod
#     def get_project_by_name(db: Session, name: str) -> Optional[Project]:
#         """Get project by name"""
#         return db.query(Project).filter(Project.name == name).first()
    
#     @staticmethod
#     def get_project_by_id(db: Session, project_id: uuid.UUID) -> Optional[Project]:
#         """Get project with all details by ID"""
#         return db.query(Project).filter(Project.id == project_id).first()
    
#     @staticmethod
#     def save_project_detail(db: Session, project_id: uuid.UUID, detail_data: ProjectDetailCreate) -> ProjectDetail:
#         """Save new detail/memory to project"""
#         db_detail = ProjectDetail(
#             project_id=project_id,
#             category=detail_data.category,
#             title=detail_data.title,
#             content=detail_data.content,
#             metadata=detail_data.metadata or {}
#         )
#         db.add(db_detail)
        
#         # Update project's updated_at timestamp
#         project = db.query(Project).filter(Project.id == project_id).first()
#         if project:
#             project.updated_at = func.now()
        
#         db.commit()
#         db.refresh(db_detail)
#         return db_detail
    
#     @staticmethod
#     def fetch_project_memory(db: Session, project_id: uuid.UUID) -> Optional[Project]:
#         """Fetch complete project with all memories"""
#         return db.query(Project).filter(Project.id == project_id).first()
    
#     @staticmethod
#     def suggest_projects(db: Session, query: str, limit: int = 5) -> List[ProjectSuggestion]:
#         """Smart project matching based on query"""
#         projects = db.query(Project).all()
#         suggestions = []
        
#         query_lower = query.lower()
#         query_words = set(query_lower.split())
        
#         for project in projects:
#             confidence = 0.0
#             reasons = []
            
#             # Check name similarity
#             if query_lower in project.name.lower():
#                 confidence += 0.4
#                 reasons.append(f"Name contains '{query_lower}'")
            
#             # Check description similarity
#             if project.description and query_lower in project.description.lower():
#                 confidence += 0.3
#                 reasons.append("Description matches")
            
#             # Check tags
#             if project.tags:
#                 tag_matches = sum(1 for tag in project.tags if any(word in tag.lower() for word in query_words))
#                 if tag_matches > 0:
#                     confidence += 0.2 * (tag_matches / len(project.tags))
#                     reasons.append(f"Tags match ({tag_matches} tags)")
            
#             # Check tech stack
#             if project.tech_stack:
#                 tech_matches = sum(1 for tech in project.tech_stack if any(word in tech.lower() for word in query_words))
#                 if tech_matches > 0:
#                     confidence += 0.1 * (tech_matches / len(project.tech_stack))
#                     reasons.append(f"Tech stack matches ({tech_matches} technologies)")
            
#             if confidence > 0.1:  # Only suggest if confidence > 10%
#                 suggestions.append(ProjectSuggestion(
#                     project_id=project.id,
#                     name=project.name,
#                     confidence=round(confidence, 2),
#                     reason="; ".join(reasons)
#                 ))
        
#         # Sort by confidence and return top results
#         return sorted(suggestions, key=lambda x: x.confidence, reverse=True)[:limit]
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from .database import Project, ProjectDetail
from .schemas import ProjectCreate, ProjectDetailCreate, ProjectSuggestion
from typing import List, Optional
import uuid

class ProjectService:
    @staticmethod
    def create_project(db: Session, project_data: ProjectCreate) -> Project:
        """Create a new project memory container"""
        db_project = Project(
            name=project_data.name,
            description=project_data.description,
            tags=project_data.tags or [],
            tech_stack=project_data.tech_stack or []
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project
    
    @staticmethod
    def get_project_by_name(db: Session, name: str) -> Optional[Project]:
        """Get project by name"""
        return db.query(Project).filter(Project.name == name).first()
    
    @staticmethod
    def get_project_by_id(db: Session, project_id: uuid.UUID) -> Optional[Project]:
        """Get project with all details by ID"""
        return db.query(Project).filter(Project.id == project_id).first()
    
    @staticmethod
    def save_project_detail(db: Session, project_id: uuid.UUID, detail_data: ProjectDetailCreate) -> ProjectDetail:
        """Save new detail/memory to project"""
        db_detail = ProjectDetail(
            project_id=project_id,
            category=detail_data.category,
            title=detail_data.title,
            content=detail_data.content,
            extradata=detail_data.extradata or {}
        )
        db.add(db_detail)
        
        # Update project's updated_at timestamp
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.updated_at = func.now()
        
        db.commit()
        db.refresh(db_detail)
        return db_detail
    
    @staticmethod
    def fetch_project_memory(db: Session, project_id: uuid.UUID) -> Optional[Project]:
        """Fetch complete project with all memories"""
        return db.query(Project).filter(Project.id == project_id).first()
    
    @staticmethod
    def suggest_projects(db: Session, query: str, limit: int = 5) -> List[ProjectSuggestion]:
        """Smart project matching based on query"""
        projects = db.query(Project).all()
        suggestions = []
        
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        for project in projects:
            confidence = 0.0
            reasons = []
            
            # Check name similarity
            if query_lower in project.name.lower():
                confidence += 0.4
                reasons.append(f"Name contains '{query_lower}'")
            
            # Check description similarity
            if project.description and query_lower in project.description.lower():
                confidence += 0.3
                reasons.append("Description matches")
            
            # Check tags
            if project.tags:
                tag_matches = sum(1 for tag in project.tags if any(word in tag.lower() for word in query_words))
                if tag_matches > 0:
                    confidence += 0.2 * (tag_matches / len(project.tags))
                    reasons.append(f"Tags match ({tag_matches} tags)")
            
            # Check tech stack
            if project.tech_stack:
                tech_matches = sum(1 for tech in project.tech_stack if any(word in tech.lower() for word in query_words))
                if tech_matches > 0:
                    confidence += 0.1 * (tech_matches / len(project.tech_stack))
                    reasons.append(f"Tech stack matches ({tech_matches} technologies)")
            
            if confidence > 0.1:  # Only suggest if confidence > 10%
                suggestions.append(ProjectSuggestion(
                    project_id=project.id,
                    name=project.name,
                    confidence=round(confidence, 2),
                    reason="; ".join(reasons)
                ))
        
        # Sort by confidence and return top results
        return sorted(suggestions, key=lambda x: x.confidence, reverse=True)[:limit]
