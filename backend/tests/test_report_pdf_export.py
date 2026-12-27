"""Integration tests untuk fitur Export Laporan Keuangan ke PDF."""


def _register_and_login(client, email: str, name: str = "Tester") -> str:
    res = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "password123"},
    )
    assert res.status_code == 201
    return res.json()["access_token"]


def _get_categories(client, token: str) -> list[dict]:
    res = client.get("/api/categories", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    return res.json()


def test_export_pdf_with_real_transactions_and_filters(client):
    token_a = _register_and_login(client, "pdf_user_a@example.com", "User A")
    token_b = _register_and_login(client, "pdf_user_b@example.com", "User B")
    cats = _get_categories(client, token_a)
    cat_1 = cats[0]["id"]
    cat_2 = cats[1]["id"] if len(cats) > 1 else cat_1

    # Buat transaksi untuk User A
    r1 = client.post(
        "/api/transactions",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "category_id": cat_1,
            "transaction_date": "2026-12-10",
            "store_name": "Pasar Kopi Indonesia",
            "items": [{"item_name": "Ice Kopi Aren", "quantity": 1, "unit_price": 28000}],
        },
    )
    assert r1.status_code == 201

    r2 = client.post(
        "/api/transactions",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "category_id": cat_2,
            "transaction_date": "2026-11-15",
            "store_name": "Alfamart Antasari",
            "items": [{"item_name": "Air Mineral", "quantity": 2, "unit_price": 5000}],
        },
    )
    assert r2.status_code == 201

    # Transaksi milik User B (tidak boleh bocor ke User A)
    rb = client.post(
        "/api/transactions",
        headers={"Authorization": f"Bearer {token_b}"},
        json={
            "category_id": cat_1,
            "transaction_date": "2026-12-12",
            "store_name": "Toko Rahasia B",
            "items": [{"item_name": "Barang B", "quantity": 1, "unit_price": 999000}],
        },
    )
    assert rb.status_code == 201

    # 1. Export bulan Desember 2026 (endpoint /api/reports/export/pdf)
    pdf_res = client.get(
        "/api/reports/export/pdf?month=12&year=2026",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert "Laporan_Keuangan_StrukIn_" in pdf_res.headers["content-disposition"]
    assert pdf_res.content.startswith(b"%PDF")
    assert len(pdf_res.content) > 1000

    # 2. Export rentang tanggal khusus + filter kategori via /api/v1/reports/export/pdf
    pdf_range = client.get(
        f"/api/v1/reports/export/pdf?start_date=2026-11-01&end_date=2026-12-31&category_id={cat_1}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert pdf_range.status_code == 200
    assert pdf_range.content.startswith(b"%PDF")


def test_export_pdf_empty_period_and_invalid_range(client):
    token = _register_and_login(client, "pdf_empty@example.com", "Empty User")

    # Periode kosong tetap menghasilkan PDF valid
    res = client.get(
        "/api/reports/export/pdf?month=1&year=2025",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF")

    # Rentang tanggal terbalik ditolak 422/400
    bad = client.get(
        "/api/reports/export/pdf?start_date=2026-12-31&end_date=2026-12-01",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert bad.status_code in (400, 422)

    # Tanpa token ditolak 401
    unauth = client.get("/api/reports/export/pdf")
    assert unauth.status_code == 401
