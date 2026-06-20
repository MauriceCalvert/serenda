import sqlite3
import pandas as pd

def create_crosstab_for_piece_meta(db_path, output_file):
    """
    Extracts data from the tPiece and tMeta tables in the SQLite database,
    builds a crosstab where rows are pieces and columns are types from meta,
    and saves the result as a tab-delimited file.
    Parameters:
    - db_path: Path to the SQLite database.
    - output_file: Path to the output tab-delimited file.
    """
    # Connect to the SQLite database
    conn = sqlite3.connect(db_path)
    # Query to extract data from tPiece and tMeta
    query = """
    SELECT 
        tPiece.ID,
        tPiece.sourceFile,
        tPiece.origin,
        tMeta.type,
        tMeta.value
    FROM tPiece
    LEFT JOIN tMeta ON tPiece.ID = tMeta.piece;
    """
    # Read the query result into a pandas DataFrame
    df = pd.read_sql_query(query, conn)
    # Close the database connection
    conn.close()
    # Create the crosstab with 'ID', 'sourceFile', 'origin' as the index and 'type' as columns
    crosstab = df.pivot_table(index=['ID', 'sourceFile', 'origin'], columns='type', values='value', aggfunc='first')
    # Reset the index to make 'ID', 'sourceFile', 'origin' part of the DataFrame columns
    crosstab.reset_index(inplace=True)
    # Sort columns for consistent output
    crosstab = crosstab.sort_index(axis=1)
    # Save the crosstab to a tab-delimited file
    crosstab.to_csv(output_file, sep='\t', index=False)
# Example usage
create_crosstab_for_piece_meta('barok.db', 'piece.meta.txt')
