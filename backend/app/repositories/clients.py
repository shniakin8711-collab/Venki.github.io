from sqlalchemy.orm import Session

from app.models import Client


class ClientRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, client_id: int) -> Client | None:
        return self.db.get(Client, client_id)

    def by_phone(self, phone: str) -> Client | None:
        return self.db.query(Client).filter(Client.phone == phone).first()

    def add(self, client: Client) -> Client:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client
