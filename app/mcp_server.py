import os
from pathlib import Path
import sys
from fastmcp.server.sessions import SessionProvider

SERVER_ROOT=Path(__file__).resolve().parents[1]
if str(SERVER_ROOT) not in sys.path:
    sys.path.insert(0,str(SERVER_ROOT))

from app.mcp_instance import mcp
from app.tools import auth,budgets,categories,reports,transactions

if __name__=="__main__":
    mcp.add_provider(SessionProvider())
    mcp.run(transport="http",host="127.0.0.1",port="8000")
