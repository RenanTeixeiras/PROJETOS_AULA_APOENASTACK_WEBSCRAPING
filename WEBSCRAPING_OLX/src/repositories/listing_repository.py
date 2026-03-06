from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..models import Listing

class ListingRepository:
    def __init__(self, db: Session):
        self.db = db

    def insert_ignore(self, item: dict) -> bool:
        obj = Listing(**item)
        self.db.add(obj)
        try:
            self.db.commit()
            return True
        except IntegrityError:
            self.db.rollback()
            return False