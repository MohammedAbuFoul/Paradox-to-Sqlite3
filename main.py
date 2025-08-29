from pypxlib import Table, AlphaField, LongField, DoubleField, TimestampField, LogicalField, TimeField, DateField, BytesField
import sqlite3
from datetime import datetime
from glob import glob

TO_SQLITE_TYPE = {AlphaField: 'TEXT', LongField: 'INT', DoubleField: 'REAL', TimestampField: 'TEXT', LogicalField: 'BOOLEAN', TimeField: 'TEXT', DateField: 'TEXT', BytesField: 'BLOB'}


def paradox_table(table_path):
    d = datetime.now()
    table = Table(table_path)
    fields = table.fields
    # create a table name from table file name
    table_name = table_path.split('\\')[-1][:-3].lower()
    # prepare sql queary for creating the table
    sql = f"CREATE TABLE IF NOT EXISTS {table_name}("
    # convert paradox table types to sqlite types
    for field in fields:
        field_type = type(fields[field])
        sql += f"{field} {TO_SQLITE_TYPE[field_type]},"
    sql = sql[:-1] + ")"
    # create table
    cur.execute(sql)
    # read paradox data
    table_data = []
    for row in table:
        row_data = []
        for f in fields:
            try:
                if type(fields[f]) in [TimeField, DateField]: row_data.append(str(row[f]))
                else: row_data.append(row[f])
            except:
                row_data.append(None)
        table_data.append(row_data)
    # preparing query for inserting the data imto sqlite db
    question_marks = ''
    for i in range(len(fields)): question_marks += '?, '
    cur.executemany(f"INSERT INTO {table_name} VALUES({question_marks[:-2]})", table_data)
    # comitting the changes to sqlite and closing paradox table
    con.commit()
    table.close()
    print(table_name, ' is done in', datetime.now()-d)

# sqlite3 connection
con = sqlite3.connect('output.db')
cur = con.cursor()

# search the folder for paradox tables ends with .DB
paradox_folder = 'C:\\paradox_data\\'
paradox_files = glob(f'{paradox_folder}\\*.DB')

# call the function for each table
for paradox_file in paradox_files:
    paradox_table(paradox_file)
# closing sqlite connection
con.close()

