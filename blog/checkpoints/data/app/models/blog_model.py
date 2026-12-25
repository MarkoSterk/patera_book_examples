from patera.database.sql import DeclarativeBaseModel


class BlogModel(DeclarativeBaseModel):
    __abstract__ = True
    __db_name__ = "blog"
