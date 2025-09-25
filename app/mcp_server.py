from mcp.server import Server
from mcp.types import Tool, TextContent
import asyncio
import json
from typing import Any, Dict, List
from sqlalchemy.orm import sessionmaker
from .database import engine, Project, ProjectDetail
from .services import ProjectService
from .schemas import ProjectCreate, ProjectDetailCreate

# Create database session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Initialize MCP Server
server = Server("memory-server")

@server.list_tools()
async def list_tools() -> List[Tool]:
    """List all available MCP tools for Claude"""
    return [
        Tool(
            name="create_project",
            description="Create a new project memory container",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Unique project name"},
                    "description": {"type": "string", "description": "Project description"},
                    "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags for project matching"},
                    "tech_stack": {"type": "array", "items": {"type": "string"}, "description": "Technologies used"}
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="save_project_detail",
            description="Save code, notes, or decisions to a project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_name": {"type": "string", "description": "Project name to save to"},
                    "category": {"type": "string", "description": "Category like 'backend', 'frontend', 'database'"},
                    "title": {"type": "string", "description": "Title of this detail/memory"},
                    "content": {"type": "string", "description": "Code, configurations, or notes"},
                    "extradata": {"type": "object", "description": "Additional metadata"}
                },
                "required": ["project_name", "category", "title", "content"]
            }
        ),
        Tool(
            name="fetch_project_memory",
            description="Load complete project context and memories",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_name": {"type": "string", "description": "Project name to load"}
                },
                "required": ["project_name"]
            }
        ),
        Tool(
            name="suggest_projects",
            description="Find existing projects that match a query",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query to match projects"},
                    "limit": {"type": "integer", "default": 5, "description": "Maximum suggestions to return"}
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="list_all_projects",
            description="List all existing projects",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Handle MCP tool calls from Claude"""
    
    # Create database session
    db = SessionLocal()
    try:
        if name == "create_project":
            # Create new project
            project_data = ProjectCreate(
                name=arguments["name"],
                description=arguments.get("description"),
                tags=arguments.get("tags", []),
                tech_stack=arguments.get("tech_stack", [])
            )
            
            # Check if project exists
            existing = ProjectService.get_project_by_name(db, project_data.name)
            if existing:
                return [TextContent(
                    type="text",
                    text=f"❌ Project '{project_data.name}' already exists. Choose a different name."
                )]
            
            project = ProjectService.create_project(db, project_data)
            return [TextContent(
                type="text",
                text=f"✅ Created project '{project.name}' successfully! I'll remember everything we build here."
            )]
        
        elif name == "save_project_detail":
            # Save detail to project
            project_name = arguments["project_name"]
            project = ProjectService.get_project_by_name(db, project_name)
            
            if not project:
                return [TextContent(
                    type="text",
                    text=f"❌ Project '{project_name}' not found. Create it first with create_project."
                )]
            
            detail_data = ProjectDetailCreate(
                category=arguments["category"],
                title=arguments["title"],
                content=arguments["content"],
                extradata=arguments.get("extradata", {})
            )
            
            detail = ProjectService.save_project_detail(db, project.id, detail_data)
            return [TextContent(
                type="text",
                text=f"💾 Saved '{detail_data.title}' to project '{project_name}' in category '{detail_data.category}'"
            )]
        
        elif name == "fetch_project_memory":
            # Load complete project memory
            project_name = arguments["project_name"]
            project = ProjectService.get_project_by_name(db, project_name)
            
            if not project:
                return [TextContent(
                    type="text",
                    text=f"❌ Project '{project_name}' not found."
                )]
            
            # Format project memory for Claude
            memory_text = f"📂 **Project: {project.name}**\n\n"
            memory_text += f"**Description:** {project.description or 'No description'}\n"
            memory_text += f"**Tech Stack:** {', '.join(project.tech_stack) if project.tech_stack else 'Not specified'}\n"
            memory_text += f"**Tags:** {', '.join(project.tags) if project.tags else 'None'}\n"
            memory_text += f"**Created:** {project.created_at.strftime('%Y-%m-%d')}\n\n"
            
            if project.details:
                memory_text += "## 📚 **Saved Memories:**\n\n"
                
                # Group details by category
                categories = {}
                for detail in project.details:
                    cat = detail.category or "Other"
                    if cat not in categories:
                        categories[cat] = []
                    categories[cat].append(detail)
                
                for category, details in categories.items():
                    memory_text += f"### {category.title()}\n"
                    for detail in details:
                        memory_text += f"**{detail.title}** ({detail.created_at.strftime('%m/%d')})\n"
                        memory_text += f"```\n{detail.content}\n```\n\n"
            else:
                memory_text += "No memories saved yet.\n"
            
            return [TextContent(
                type="text",
                text=memory_text
            )]
        
        elif name == "suggest_projects":
            # Suggest matching projects
            query = arguments["query"]
            limit = arguments.get("limit", 5)
            
            suggestions = ProjectService.suggest_projects(db, query, limit)
            
            if not suggestions:
                return [TextContent(
                    type="text",
                    text=f"🔍 No existing projects match '{query}'. Would you like to create a new project?"
                )]
            
            suggestion_text = f"🔍 **Found {len(suggestions)} project(s) matching '{query}':**\n\n"
            for i, suggestion in enumerate(suggestions, 1):
                confidence_bar = "🟢" if suggestion.confidence > 0.7 else "🟡" if suggestion.confidence > 0.4 else "🟠"
                suggestion_text += f"{i}. **{suggestion.name}** {confidence_bar} ({int(suggestion.confidence * 100)}%)\n"
                suggestion_text += f"   *{suggestion.reason}*\n\n"
            
            suggestion_text += "To load a project, say something like: 'Load project [ProjectName]' or 'Yes, that's the one'"
            
            return [TextContent(
                type="text",
                text=suggestion_text
            )]
        
        elif name == "list_all_projects":
            # List all projects
            projects = db.query(Project).all()
            
            if not projects:
                return [TextContent(
                    type="text",
                    text="📋 No projects created yet. Start by creating a new project!"
                )]
            
            project_text = f"📋 **Your Projects ({len(projects)} total):**\n\n"
            for project in projects:
                detail_count = len(project.details)
                last_updated = project.updated_at.strftime('%Y-%m-%d')
                project_text += f"• **{project.name}** - {detail_count} memories (updated: {last_updated})\n"
                if project.description:
                    project_text += f"  _{project.description}_\n"
                project_text += "\n"
            
            return [TextContent(
                type="text",
                text=project_text
            )]
        
        else:
            return [TextContent(
                type="text", 
                text=f"❌ Unknown tool: {name}"
            )]
    
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"❌ Error: {str(e)}"
        )]
    
    finally:
        db.close()

# MCP Server entry point
async def run_mcp_server():
    """Run the MCP server"""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )