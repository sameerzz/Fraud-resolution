# database.py

import sqlite3


class Database:

    def __init__(self, db_path):
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row

    def fetch_all(self, query, params=()):
        cursor = self.connection.execute(query, params)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def fetch_one(self, query, params=()):
        row = self.connection.execute(
            query, params
        ).fetchone()

        return dict(row) if row else None

    def execute(self, query, params=()):
        with self.connection:
            self.connection.execute(query, params)

    def close(self):
        self.connection.close()

    def get_kyc_status(self, customer_id):
        return self.fetch_all(
            """
            SELECT kyc_status, last_verified_on, renewal_due_on, renewal_required
            FROM kyc_records WHERE customer_id = ?
            """,
            (customer_id,),
        )

    def search_communications(self, customer_id, start, end, keyword):
        return self.fetch_all(
            """
            SELECT channel, sender, purpose, business_reference, message_text,
                   sent_at, domain, delivery_status
            FROM communication_logs WHERE customer_id = ?
            AND date(sent_at) BETWEEN ? AND ?
            AND instr(lower(message_text || ' ' || purpose || ' ' ||
                coalesce(sender,'')), lower(?)) > 0
            ORDER BY sent_at DESC LIMIT 10
            """,
            (customer_id, start, end, keyword),
        )

    def search_fraud_reports(self, sender, domain):
        return self.fetch_all(
            """
            SELECT sender, domain, report_type, reported_at, status
            FROM fraud_reports WHERE sender = nullif(?, '') COLLATE NOCASE
            OR domain = nullif(?, '') COLLATE NOCASE
            ORDER BY reported_at DESC LIMIT 10
            """,
            (sender, domain),
        )

    def get_transactions(self, customer_id, start, end, amount, direction, mode):
        return self.fetch_all(
            """
            SELECT transaction_id, amount, direction, mode, t.status,
                   counterparty, transaction_at
            FROM transactions t JOIN bank_accounts a USING(account_id)
            WHERE a.customer_id = ? AND date(transaction_at) BETWEEN ? AND ?
            AND (? IS NULL OR amount = ?) AND (? IS NULL OR direction = ?)
            AND (? IS NULL OR mode = ? COLLATE NOCASE)
            ORDER BY transaction_at DESC LIMIT 10
            """,
            (customer_id, start, end, amount, amount, direction, direction, mode, mode),
        )

    def get_emi_status(self, customer_id):
        return self.fetch_all(
            """
            SELECT loan_id, loan_type, status, emi_amount, next_due_date,
                   overdue_amount, outstanding_balance
            FROM loan_accounts WHERE customer_id = ?
            """,
            (customer_id,),
        )

    def get_card_status(self, customer_id):
        return self.fetch_all(
            """
            SELECT card_number_masked, card_type, c.status FROM cards c
            JOIN bank_accounts USING(account_id) WHERE customer_id = ?
            """,
            (customer_id,),
        )

    def get_reward_points(self, customer_id):
        return self.fetch_all(
            """
            SELECT points, expiry_date, status FROM reward_accounts WHERE customer_id = ?
            """,
            (customer_id,),
        )

    def get_fraud_ticket_status(self, customer_id, ticket_id):
        return self.fetch_all(
            """
            SELECT ticket_id, issue_type, status, priority, created_on, updated_on
            FROM fraud_tickets WHERE customer_id = ?
            AND (? IS NULL OR ticket_id = ?) ORDER BY updated_on DESC LIMIT 10
            """,
            (customer_id, ticket_id, ticket_id),
        )

    def get_domain_status(self, host):
        return self.fetch_one(
            "SELECT status FROM approved_domains WHERE domain = ?", (host,)
        )

    def create_fraud_ticket(self, ticket_id, customer_id, issue, priority, today, ref):
        # Lock before checking so concurrent requests cannot create duplicates.
        with self.connection:
            self.connection.execute("BEGIN IMMEDIATE")
            existing = self.fetch_one(
                """SELECT ticket_id, status FROM fraud_tickets
                   WHERE customer_id = ? AND issue_type = ?
                   AND notes = ? COLLATE NOCASE LIMIT 1""",
                (customer_id, issue, ref),
            )
            if existing:
                return {"created": False, **existing}
            self.connection.execute(
                """INSERT INTO fraud_tickets
                   (ticket_id, customer_id, issue_type, status, priority,
                    created_on, updated_on, notes)
                   VALUES (?, ?, ?, 'OPEN', ?, ?, ?, ?)""",
                (ticket_id, customer_id, issue, priority, today, today, ref),
            )
        return {"created": True, "ticket_id": ticket_id, "status": "OPEN"}
