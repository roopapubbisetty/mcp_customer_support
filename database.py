import sqlite3
from datetime import datetime
from typing import Optional
from pathlib import Path

# DATABASE_NAME = "tickets.db"
DATABASE_PATH=Path(__file__).parent/"tickets.db"

def get_db():
    """
    Create a new SQLite database session.
    """

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """
    Create the tickets table if it does not exist.
    """

    connection = get_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                subject TEXT NOT NULL,
                description TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'open',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        connection.commit()

    finally:
        connection.close()


def create_ticket(
    connection,
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    priority: str = "medium",
):
    """
    Create a new ticket using the provided database session.
    """

    cursor = connection.cursor()

    now = datetime.now().isoformat(timespec="seconds")

    cursor.execute(
        """
        INSERT INTO tickets (
            customer_name,
            customer_email,
            subject,
            description,
            priority,
            status,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            customer_name,
            customer_email,
            subject,
            description,
            priority,
            "open",
            now,
            now,
        ),
    )

    ticket_id = cursor.lastrowid

    return ticket_id


def get_ticket(connection, ticket_id: int):
    """
    Retrieve a ticket using the provided database session.
    """

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM tickets
        WHERE id = ?
        """,
        (ticket_id,),
    )

    ticket = cursor.fetchone()

    if ticket is None:
        return None

    return dict(ticket)


def search_tickets(
    connection,
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
):
    """
    Search tickets using the provided database session.
    """

    cursor = connection.cursor()

    query = """
        SELECT *
        FROM tickets
        WHERE 1 = 1
    """

    parameters = []

    if keyword:
        query += """
            AND (
                customer_name LIKE ?
                OR customer_email LIKE ?
                OR subject LIKE ?
                OR description LIKE ?
            )
        """

        keyword_value = f"%{keyword}%"

        parameters.extend(
            [
                keyword_value,
                keyword_value,
                keyword_value,
                keyword_value,
            ]
        )

    if status:
        query += " AND status = ?"
        parameters.append(status)

    if priority:
        query += " AND priority = ?"
        parameters.append(priority)

    query += " ORDER BY created_at DESC"

    cursor.execute(query, parameters)

    tickets = cursor.fetchall()

    return [dict(ticket) for ticket in tickets]


def update_ticket(
    connection,
    ticket_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    description: Optional[str] = None,
):
    """
    Update an existing ticket using the provided database session.
    """

    cursor = connection.cursor()

    fields = []
    values = []

    if status is not None:
        fields.append("status = ?")
        values.append(status)

    if priority is not None:
        fields.append("priority = ?")
        values.append(priority)

    if description is not None:
        fields.append("description = ?")
        values.append(description)

    if not fields:
        return {
            "success": False,
            "message": "No fields were provided for update.",
        }

    fields.append("updated_at = ?")

    values.append(
        datetime.now().isoformat(timespec="seconds")
    )

    values.append(ticket_id)

    query = f"""
        UPDATE tickets
        SET {", ".join(fields)}
        WHERE id = ?
    """

    cursor.execute(query, values)

    if cursor.rowcount == 0:
        return {
            "success": False,
            "message": f"Ticket {ticket_id} was not found.",
        }

    return {
        "success": True,
        "message": f"Ticket {ticket_id} updated successfully.",
    }