from sqlalchemy import create_engine, text

def select_client(schema:str, table_name:str):
    name_table = f"{schema}.{table_name}"
    text_query = text(f"""
        SELECT 
            id, 
            document_number, 
            full_name, 
            state_assigment, 
            date_assigment, 
            state_contact, 
            date_state_contact, 
            text_1, 
            text_2, 
            text_3, 
            text_4, 
            text_5, 
            text_6, 
            text_7, 
            text_8, 
            text_9, 
            text_10, 
            date_1, 
            date_2, 
            date_3, 
            date_4, 
            date_5, 
            date_6, 
            date_7, 
            date_8, 
            date_9, 
            date_10, 
            number_1, 
            number_2, 
            number_3, 
            number_4, 
            number_5, 
            number_6, 
            number_7, 
            number_8
        FROM {name_table};""")
    return text_query
    