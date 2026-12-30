from datetime import date
from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session


class ReportService:
    def __init__(self, db: Session):
        self.db = db

    def budget_vs_actual(self, user_id: int, year: int, month: int) -> dict:
        if year < 1:
            raise ValueError("Year must be greater than 0.")
        if month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12.")

        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1)
        else:
            month_end = date(year, month + 1, 1)



        query = text(
            """
            with budget_total as (
                select b.category_id, sum(b.planned_amount) as total_planned
                from budgets b
                where b.user_id = :user_id
                and b.month = :month
                and b.year = :year
                group by b.category_id
            ),
            spend_total as (
                select t.category_id,sum(t.amount) as total_spend
                from transactions t
                where t.user_id = :user_id
                and t.date >= :month_start
                and t.date < :month_end
                group by t.category_id
            )
            select c.id as category_id,c.name as category_name,coalesce(bt.total_planned,0) as planned_amount,
            coalesce(st.total_spend,0) as spent_amount
            from budget_total bt
            left join categories c on c.id = bt.category_id
            left join spend_total st on st.category_id = bt.category_id
            order by c.name
            
            """
        )

        rows = self.db.execute(query,{
                "user_id": user_id,
                "month": month,
                "year": year,
                "month_start": month_start,
                "month_end": month_end,
        }).mappings()

        categories = []
        total_planned = Decimal("0")
        total_actual = Decimal("0")

        for row in rows:
            planned = Decimal(str(row["planned_amount"] or 0))
            actual = Decimal(str(row["spent_amount"] or 0))
            remaining = planned - actual
            percentage_used = (float((actual / planned) * Decimal("100")) if planned != 0 else (100.0 if actual > 0 else 0.0))

            categories.append({
                "category_id": row["category_id"],
                "category_name": row["category_name"],
                "planned_amount": planned,
                "actual_amount": actual,
                "remaining": remaining,
                "percentage_used": percentage_used,
                "over_budget": actual > planned,
            })
            total_planned += planned
            total_actual += actual

        return {
            "year": year,
            "month": month,
            "total_planned": total_planned,
            "total_actual": total_actual,
            "total_remaining": total_planned - total_actual,
            "categories": categories,
        }

    def get_monthly_report(self,user_id:int,year:int,month:int) -> dict:
        if year < 1:
            raise ValueError("Year must be greater than 0.")
        if month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12.")

        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1)
        else:
            month_end = date(year, month + 1, 1)

        query = text(
            """
            with budget_total as(
             select sum(bt.planned_amount) as total_planned
             from budgets bt
             where bt.user_id = :user_id
             and bt.month = :month
             and bt.year = :year
            ),
            spend_total as (
             select count(t.id) as transaction_count,sum(t.amount) as spent_amount
             from transactions t
             where t.user_id = :user_id
             and t.date >= :month_start
             and t.date < :month_end
            )
            select :year as year,:month as month,coalesce(bt.total_planned,0) as total_planned,
            coalesce(st.spent_amount,0) as total_actual, st.transaction_count as total_transactions
            from budget_total bt
            cross join spend_total st
            """
        )

        total_budget = Decimal("0")
        total_spent = Decimal("0")

        row = self.db.execute(query,{
            "user_id": user_id,
            "month": month,
            "year": year,
            "month_start": month_start,
            "month_end": month_end,
        }).mappings().one()

        total_budget += Decimal(str(row["total_planned"]))
        total_spent += Decimal(str(row["total_actual"]))
        transaction_count = row["total_transactions"]
        remaining = total_budget - total_spent
        return{
            "year" : year,
            "month" : month,
            "total_planned": total_budget,
            "total_actual": total_spent,
            "remaining": remaining,
            "transaction_count": transaction_count,
        }


def budget_vs_actual(db: Session, user_id: int, year: int, month: int) -> dict:
    return ReportService(db).budget_vs_actual(user_id, year, month)

def get_monthly_report(db: Session,user_id:int,year:int,month:int) -> dict:
    return ReportService(db).get_monthly_report(user_id,year,month)