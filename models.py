from dataclasses import dataclass
from typing import Optional


@dataclass
class Ticket:
    id: int
    customer_name: str
    customer_email: str
    subject: str
    description: str
    priority: str
    status: str
    created_at: str
    updated_at: str