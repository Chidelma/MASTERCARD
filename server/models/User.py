from dataclasses import dataclass


@dataclass
class User:
    id: int
    first_name: str
    last_name: str
    home_address: str
