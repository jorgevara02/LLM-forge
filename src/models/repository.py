#################################################################################
# REFERENCES
#
# ORM Querying Guide:
# https://docs.sqlalchemy.org/en/20/orm/queryguide/index.html
#
##################################################################################

from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base, SessionFactory
from src.models.domain import NewModel, RegisteredModel
from src.models.exceptions import ModelAlreadyExistsError


class LLM(Base):
    __tablename__ = "llm"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    org: Mapped[str]
    sha: Mapped[str]
    size_bytes: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )


def _to_domain(row: LLM) -> RegisteredModel:
    return RegisteredModel(
        id=row.id,
        name=row.name,
        org=row.org,
        sha=row.sha,
        size_bytes=row.size_bytes,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


class SQLiteRepository:
    def __init__(self):
        self.session_factory = SessionFactory

    def get_model_by_name(self, model_name: str) -> RegisteredModel | None:
        with self.session_factory() as session:
            row = session.scalars(select(LLM).where(LLM.name == model_name)).one_or_none()
            return None if row is None else _to_domain(row)

    def get_models(self) -> Sequence[RegisteredModel]:
        with self.session_factory() as session:
            return [_to_domain(row) for row in session.scalars(select(LLM)).all()]

    def register_model(self, model: NewModel) -> RegisteredModel:
        row = LLM(
            name=model.name,
            org=model.org,
            sha=model.sha,
            size_bytes=model.size_bytes,
        )
        with self.session_factory() as session:
            session.add(row)
            try:
                session.commit()
            except IntegrityError as err:
                raise ModelAlreadyExistsError(model.name) from err
            session.refresh(row)
            return _to_domain(row)

    def delete_model(self, model_id: int) -> None:
        with self.session_factory() as session:
            session.execute(delete(LLM).where(LLM.id == model_id))
            session.commit()
