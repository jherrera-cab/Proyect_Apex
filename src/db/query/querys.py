from sqlalchemy import text

def select_client(schema:str, table_name:str):
    name_table = f"{schema}.{table_name}"
    text_query = text(f"""
        SELECT 
            document_number, 
            state_assigment, 
            date_assigment
            
        FROM {name_table};""")
    return text_query
    