from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..models import Quote

class QuoteRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert_quote(self, text: str, author: str, tags: str) -> bool:
        """
        Insere se não existir (baseado no UniqueConstraint text+author).
        Retorna True se inseriu, False se já existia.
        """
        q = Quote(text=text, author=author, tags=tags)
        self.db.add(q)
        try:
            self.db.commit()
            return True
        except IntegrityError:
            self.db.rollback()
            return False

    def count(self) -> int:
        return self.db.scalar(select(Quote).count())  # type: ignore[attr-defined]