from fastmcp import Context
from fastmcp.server.sessions import SessionId

from app.db.context import get_db
from app.mcp_instance import mcp
from app.schemas import BudgetVsActualResponse,MonthlyReportItem
from app.services import budget_vs_actual,get_monthly_report
from app.tools.helpers import get_user_id

@mcp.tool()
async def get_budget_vs_actual(year:int,month:int,session_id:SessionId,ctx:Context)->BudgetVsActualResponse:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        return BudgetVsActualResponse(**budget_vs_actual(db,user_id,year,month))

@mcp.tool()
async def monthly_report(year:int,month:int,session_id:SessionId,ctx:Context)->MonthlyReportItem:
    user_id=await get_user_id(session_id)
    with get_db() as db:
        return MonthlyReportItem(**get_monthly_report(db,user_id,year,month))
