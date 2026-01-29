from sqlalchemy import create_engine, inspect

engine = create_engine('sqlite:///Chinook.sqlite')

inspector = inspect(engine)
table_names = inspector.get_table_names()

print(table_names)
