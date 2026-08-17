from mcp.server import MCPServer

from database import (
    get_db,
    initialize_database,
    create_ticket,
    get_ticket,
    search_tickets,
    update_ticket,
)


# Create MCP server

mcp = MCPServer("Customer Support Server")


# Initialize SQLite database

initialize_database()


@mcp.tool()
def create_support_ticket(
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    priority: str = "medium",
) -> dict:
    """
    Create a new customer support ticket.

    Args:
        customer_name: Name of the customer.
        customer_email: Customer email address.
        subject: Short summary of the issue.
        description: Detailed description of the problem.
        priority: Ticket priority: low, medium, high, or critical.
    """

    allowed_priorities = {
        "low",
        "medium",
        "high",
        "critical",
    }

    priority = priority.lower()

    if priority not in allowed_priorities:
        return {
            "success": False,
            "message": (
                "Invalid priority. "
                "Use low, medium, high, or critical."
            ),
        }

    # Create database session
    connection = get_db()

    try:
        # Perform database operation
        ticket_id = create_ticket(
            connection=connection,
            customer_name=customer_name,
            customer_email=customer_email,
            subject=subject,
            description=description,
            priority=priority,
        )

        # Commit transaction
        connection.commit()

        return {
            "success": True,
            "ticket_id": ticket_id,
            "message": (
                f"Support ticket #{ticket_id} "
                "created successfully."
            ),
        }

    except Exception as error:
        # Rollback if something goes wrong
        connection.rollback()

        return {
            "success": False,
            "message": f"Failed to create ticket: {error}",
        }

    finally:
        # Close database session
        connection.close()


@mcp.tool()
def get_support_ticket(ticket_id: int) -> dict:
    """
    Retrieve a support ticket by its ID.

    Args:
        ticket_id: The unique ticket ID.
    """

    # Create database session
    connection = get_db()

    try:
        ticket = get_ticket(
            connection=connection,
            ticket_id=ticket_id,
        )

        if ticket is None:
            return {
                "success": False,
                "message": f"Ticket {ticket_id} not found.",
            }

        return {
            "success": True,
            "ticket": ticket,
        }

    finally:
        # Close database session
        connection.close()


@mcp.tool()
def search_support_tickets(
    keyword: str = "",
    status: str = "",
    priority: str = "",
) -> dict:
    """
    Search customer support tickets.

    Args:
        keyword: Search customer name, email, subject, or description.
        status: Filter by status: open, in_progress, resolved, or closed.
        priority: Filter by priority: low, medium, high, or critical.
    """

    allowed_statuses = {
        "",
        "open",
        "in_progress",
        "resolved",
        "closed",
    }

    allowed_priorities = {
        "",
        "low",
        "medium",
        "high",
        "critical",
    }

    status = status.lower()
    priority = priority.lower()

    if status not in allowed_statuses:
        return {
            "success": False,
            "message": (
                "Invalid status. Use open, in_progress, "
                "resolved, or closed."
            ),
        }

    if priority not in allowed_priorities:
        return {
            "success": False,
            "message": (
                "Invalid priority. Use low, medium, "
                "high, or critical."
            ),
        }

    # Create database session
    connection = get_db()

    try:
        tickets = search_tickets(
            connection=connection,
            keyword=keyword or None,
            status=status or None,
            priority=priority or None,
        )

        return {
            "success": True,
            "count": len(tickets),
            "tickets": tickets,
        }

    finally:
        # Close database session
        connection.close()


@mcp.tool()
def update_support_ticket(
    ticket_id: int,
    status: str = "",
    priority: str = "",
    description: str = "",
) -> dict:
    """
    Update an existing support ticket.

    Args:
        ticket_id: Ticket ID.
        status: New status.
        priority: New priority.
        description: New ticket description.
    """

    allowed_statuses = {
        "open",
        "in_progress",
        "resolved",
        "closed",
    }

    allowed_priorities = {
        "low",
        "medium",
        "high",
        "critical",
    }

    if status:
        status = status.lower()

        if status not in allowed_statuses:
            return {
                "success": False,
                "message": (
                    "Invalid status. Use open, in_progress, "
                    "resolved, or closed."
                ),
            }

    if priority:
        priority = priority.lower()

        if priority not in allowed_priorities:
            return {
                "success": False,
                "message": (
                    "Invalid priority. Use low, medium, "
                    "high, or critical."
                ),
            }

    # Create database session
    connection = get_db()

    try:
        result = update_ticket(
            connection=connection,
            ticket_id=ticket_id,
            status=status or None,
            priority=priority or None,
            description=description or None,
        )

        # Commit only if update was successful
        if result["success"]:
            connection.commit()
        else:
            connection.rollback()

        return result

    except Exception as error:
        connection.rollback()

        return {
            "success": False,
            "message": f"Failed to update ticket: {error}",
        }

    finally:
        # Close database session
        connection.close()


if __name__ == "__main__":
    mcp.run()