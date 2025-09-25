#!/usr/bin/env python3
import asyncio
import sys
import os
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger('mcp_server')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def main():
    logger.info("🚀 Starting MCP Memory Server...")
    
    try:
        # Test database first
        from app.database import engine, Base
        with engine.connect() as conn:
            logger.info("✅ Database connected")
        
        # Create tables
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Tables ready")
        
        # Start MCP server
        from app.mcp_server import run_mcp_server
        logger.info("✅ MCP server starting...")
        await run_mcp_server()
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())