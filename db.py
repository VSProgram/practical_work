import pyodbc
from docx import Document
import pandas.io.sql as psql
import pandas as pd
import matplotlib.pyplot as plt

test_prod = False

class DataB():
    def __init__(self,driver,server,database,trusted_connection,table):
        self.driver = driver
        self.server = server
        self.database = database
        self.trusted_connection = trusted_connection
        self.table = table
        self.conn_str = (f"DRIVER={self.driver}; SERVER={self.server}; DATABASE={self.database}; Trusted_Connection={self.trusted_connection};")


        try:
            self.conn = pyodbc.connect(self.conn_str)
            print('Успешное подключение!')
        except Exception as e:
            print('Ошибка подключения!',e)
            self.conn.close()


    def select_data(self):
        rows = self.conn.cursor().execute(f'SELECT * FROM {self.table}').fetchall()
        for row in rows:
            print(row)
        return rows

    def add_data(self,name,category):
        try:
            cursor = self.conn.cursor()
            cursor.execute(f'INSERT INTO {self.table} (name,cat_ID) VALUES (?,?)',(f'{name}',f'{category}'))
            self.conn.commit()
            return True
 
        except Exception as e:
            print('Ошибка добавления!',e)
            if test_prod == True:
                cursor.close()
                self.conn.close()

    def delete_data(self,id):
        try:
            cursor = self.conn.cursor()
            cursor.execute(f'DELETE FROM {self.table} WHERE ID = {id}')
        except Exception as e:
            print(e)
            if test_prod == True:
                cursor.close()
                self.conn.close()
        return True
        
    def edit_data(self, ID, name, cat_ID, table):
        try:
            cursor = self.conn.cursor()

            query = f"UPDATE {table} SET name = ?, cat_ID = ? WHERE ID = ?"
            cursor.execute(query, (name, cat_ID, ID))
            self.conn.commit()
            print("Успешное изменение!")
            return True
        except pyodbc.Error as e:
            print("Ошибка в edit_data:", e)
            self.conn.rollback()
            return False


    def close_connection(self):
            try:
                self.conn.close()
                print('Успешное отключение!')
            except Exception as e:
                print('Ошибка отключения!',e)


    def add_col(self):
        try:
            cursor = self.conn.cursor()
            query = f"ALTER TABLE dbo.product ADD path_image text "
            cursor.execute(query)
            self.conn.commit()
            print("Успешное изменение!")
        except Exception as e:
            print('Ошибка отключения!',e)       


    def add_image(self, path_image, id):
        try:
            cursor = self.conn.cursor()

            query = f"UPDATE {self.table} SET path_image = ? WHERE ID = ?"
            cursor.execute(query, (path_image,id))
            self.conn.commit()
            print("Успешное изменение!")
            return True
        except pyodbc.Error as e:
            print("Ошибка в edit_data:", e)
            self.conn.rollback()
            return False

    def show_image(self,id):
        row = self.conn.cursor().execute(f'SELECT path_image FROM {self.table} WHERE ID = {id}').fetchall()
        return row


    def import_word(self):
        try:
            request_sql = f'SELECT * FROM {self.table}'
            cursor = self.conn.cursor()
            df = psql.read_sql_query(request_sql,self.conn)

            document = Document()
            document.add_heading('Отчёт',1)
            rows, columns = df.shape
            table = document.add_table(rows=1, cols=columns) 
            table.style = "Colorful List Accent 1" 

            hdr_cells = table.rows[0].cells
            for i in range(columns):
                hdr_cells[i].text = list(df.columns.values)[i]

            for row in range(rows):
                row_cells = table.add_row().cells
                row_data = df.iloc[row].tolist()
                for column in range(columns):
                    row_cells[column].text = str(row_data[column])
            document.save('test_docx.docx') 
            return True
        except Exception as e:
            print(e)
            if test_prod == True:
                cursor.close()
                self.conn.close()
        
    
    def import_pdf(self):
        try:
            request_sql = f'SELECT * FROM {self.table}'
            cursor = self.conn.cursor()
            df = psql.read_sql_query(request_sql,self.conn)
            fig, ax = plt.subplots()
            ax.axis('tight')
            ax.axis('off')
            ax.table(cellText=df.values, colLabels=df.columns, loc='center')
            plt.savefig('test_pdf.pdf')
            return True
        except Exception as e:
            print(e)
            if test_prod == True:
                cursor.close()
                self.conn.close()



