import os

from .mcp_instance import mcp
from .tools import auth,budgets,categories,reports,transactions

if __name__=="__main__":
    mcp.run(transport="http",host="127.0.0.1",port="8000")
