"""Service Dashboard & Laporan Periode dengan perhitungan deterministik."""

from collections import defaultdict
from datetime import date
from decimal import Decimal

from app.business_logic.exceptions import StrukInDomainError
from app.business_logic.interfaces.repositories import ITransactionRepository
from app.schemas.dashboard import (
    CategoryBreakdownItem,
    DashboardSummary,
    MonthlyReportResponse,
    ReportTransactionRow,
    TrendPoint,
)


class ReportService:
    def __init__(self, transaction_repo: ITransactionRepository) -> None:
        self._transactions = transaction_repo

    @staticmethod
    def _validate_date_range(start_date: date | None, end_date: date | None) -> None:
        if start_date and end_date and start_date > end_date:
            raise StrukInDomainError(
                "Tanggal mulai tidak boleh lebih besar dari tanggal akhir.",
                error_code="INVALID_DATE_RANGE",
                status_code=400,
            )

    def get_summary(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        category_id: int | None = None,
    ) -> DashboardSummary:
        self._validate_date_range(start_date, end_date)
        txs = self._transactions.list_by_user(
            user_id=user_id,
            month=month,
            year=year,
            category_id=category_id,
            start_date=start_date,
            end_date=end_date,
        )
        count = len(txs)
        total = sum((tx.total_amount for tx in txs), Decimal("0.00")).quantize(Decimal("0.01"))
        avg = (total / count).quantize(Decimal("0.01")) if count > 0 else Decimal("0.00")
        return DashboardSummary(
            month=month,
            year=year,
            total_expense=total,
            transaction_count=count,
            average_expense=avg,
        )

    def get_category_breakdown(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        category_id: int | None = None,
    ) -> list[CategoryBreakdownItem]:
        self._validate_date_range(start_date, end_date)
        txs = self._transactions.list_by_user(
            user_id=user_id,
            month=month,
            year=year,
            category_id=category_id,
            start_date=start_date,
            end_date=end_date,
        )
        grouped: dict[int, dict] = {}
        for tx in txs:
            cat_id = tx.category_id
            cat_name = tx.category.name if tx.category else f"Kategori #{cat_id}"
            if cat_id not in grouped:
                grouped[cat_id] = {
                    "category_id": cat_id,
                    "category_name": cat_name,
                    "total_amount": Decimal("0.00"),
                    "transaction_count": 0,
                }
            grouped[cat_id]["total_amount"] += tx.total_amount
            grouped[cat_id]["transaction_count"] += 1

        result = [
            CategoryBreakdownItem(
                category_id=v["category_id"],
                category_name=v["category_name"],
                total_amount=v["total_amount"].quantize(Decimal("0.01")),
                transaction_count=v["transaction_count"],
            )
            for v in grouped.values()
        ]
        result.sort(key=lambda x: x.total_amount, reverse=True)
        return result

    def get_trends(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        category_id: int | None = None,
    ) -> list[TrendPoint]:
        self._validate_date_range(start_date, end_date)
        txs = self._transactions.list_by_user(
            user_id=user_id,
            month=month,
            year=year,
            category_id=category_id,
            start_date=start_date,
            end_date=end_date,
        )
        use_daily = bool(month) or (
            start_date is not None and end_date is not None and (end_date - start_date).days <= 45
        )
        buckets: dict[str, dict] = defaultdict(lambda: {"total": Decimal("0.00"), "count": 0})
        for tx in txs:
            key = tx.transaction_date.strftime("%Y-%m-%d" if use_daily else "%Y-%m")
            buckets[key]["total"] += tx.total_amount
            buckets[key]["count"] += 1

        return [
            TrendPoint(
                period=period,
                total_amount=buckets[period]["total"].quantize(Decimal("0.01")),
                transaction_count=buckets[period]["count"],
            )
            for period in sorted(buckets.keys())
        ]

    def get_monthly_report(self, user_id: int, month: int, year: int) -> MonthlyReportResponse:
        summary = self.get_summary(user_id=user_id, month=month, year=year)
        by_category = self.get_category_breakdown(user_id=user_id, month=month, year=year)
        txs = self._transactions.list_by_user(user_id=user_id, month=month, year=year)
        recent = [
            {
                "id": tx.id,
                "transaction_date": tx.transaction_date.isoformat(),
                "store_name": tx.store_name,
                "category_name": tx.category.name if tx.category else "-",
                "total_amount": str(tx.total_amount),
            }
            for tx in txs[:10]
        ]
        return MonthlyReportResponse(
            month=month,
            year=year,
            summary=summary,
            by_category=by_category,
            recent_transactions=recent,
        )

    def get_report_transactions(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        category_id: int | None = None,
    ) -> list[ReportTransactionRow]:
        self._validate_date_range(start_date, end_date)
        txs = self._transactions.list_by_user(
            user_id=user_id,
            month=month,
            year=year,
            category_id=category_id,
            start_date=start_date,
            end_date=end_date,
        )
        return [
            ReportTransactionRow(
                id=tx.id,
                transaction_date=tx.transaction_date,
                store_name=tx.store_name,
                category_name=tx.category.name if tx.category else "-",
                total_amount=tx.total_amount,
            )
            for tx in txs
        ]

    def get_period_export_data(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        category_id: int | None = None,
    ) -> dict:
        """Mengambil data agregat deterministik dari database untuk ekspor laporan."""
        self._validate_date_range(start_date, end_date)
        txs = self._transactions.list_by_user(
            user_id=user_id,
            month=month,
            year=year,
            category_id=category_id,
            start_date=start_date,
            end_date=end_date,
        )
        count = len(txs)
        total = sum((tx.total_amount for tx in txs), Decimal("0.00")).quantize(Decimal("0.01"))
        avg = (total / count).quantize(Decimal("0.01")) if count > 0 else Decimal("0.00")

        grouped: dict[int, dict] = {}
        tx_rows: list[dict] = []
        for tx in txs:
            cat_id = tx.category_id
            cat_name = tx.category.name if tx.category else f"Kategori #{cat_id}"
            if cat_id not in grouped:
                grouped[cat_id] = {
                    "category_id": cat_id,
                    "category_name": cat_name,
                    "total_amount": Decimal("0.00"),
                    "transaction_count": 0,
                }
            grouped[cat_id]["total_amount"] += tx.total_amount
            grouped[cat_id]["transaction_count"] += 1
            tx_rows.append(
                {
                    "id": tx.id,
                    "transaction_date": tx.transaction_date,
                    "store_name": tx.store_name,
                    "category_name": cat_name,
                    "total_amount": tx.total_amount,
                }
            )

        category_rows = sorted(
            grouped.values(),
            key=lambda x: x["total_amount"],
            reverse=True,
        )
        return {
            "total_expense": total,
            "transaction_count": count,
            "average_expense": avg,
            "category_rows": category_rows,
            "transactions": tx_rows,
        }
