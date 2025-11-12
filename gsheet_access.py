import os
import gspread
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
from dotenv import load_dotenv
from my_logs import *
from io import StringIO

# Load environment variables from .env file
load_dotenv()

# Google Sheets Configuration
GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
GOOGLE_CREDENTIALS_JSON = os.getenv('GOOGLE_CREDENTIALS_JSON')  # Path to JSON file


class MyWorkbooks:
    SANITY = "Nadav Sanity Testing"
    BASELINE = "Nadav Baseline"


class MySheets:
    ERRORS = "ERRORS"
    BENCHMARK = "Benchmark"
    GEMINI = "Gemini"
    COMPETE = "Nadav-Gemini"


class Status:
    PASS = "PASS"
    FAIL = "FAIL"


def get_google_sheet(workbook_name, sheet_name):

    # Define the scope for accessing Google Sheets
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

    # Authenticate using a service account JSON key file
    credentials = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_CREDENTIALS_JSON, scope)
    client = gspread.authorize(credentials)

    # Open the Google Sheet workbook
    workbook = client.open(workbook_name)  # Replace with your workbook name

    # Access a specific sheet by name
    sheet = workbook.worksheet(sheet_name)  # Replace with your specific sheet name

    # Open the Google Sheet by name
    # sheet = client.open("Nadav Baseline").sheet1  # Access the first sheet

    # Example: Read all data from the sheet
    # data = sheet.get_all_records()
    # print(data)

    return sheet


def write_df_to_cell(sheet, row, col, df):
    # sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.GEMINI)

    # Alternative using target cell
    # sheet.update_acell(target_cell, df_csv)

    # Write the CSV string to the cell
    # Serialize DataFrame to CSV string
    if len(df) > 1000:
        df_csv = "Output too long"
    else:
        df_csv = df.to_csv(index=False)

    if df_csv.strip() and len(df_csv) < 256000:  # Ensure the answer is not empty and not too long
        # logging.info(f"{df_csv}")
        try:
            sheet.update_cell(row, col, df_csv)
        except Exception as err:
            MyLogs.ERRORS.write_line(f"\nFailed to write to sheet: {err}")


def read_df_from_cell(sheet, target_cell):
    # sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.BENCHMARK)

    # To deserialize:
    df_csv_from_sheet = sheet.acell(target_cell).value
    df_from_csv = pd.read_csv(StringIO(df_csv_from_sheet))
    return df_from_csv


def example(sheet):
    # Read questions from the first column
    questions = sheet.col_values(1)  # Get all values from the first column

    # Iterate over the questions and write answers in the second column
    for i, question in enumerate(questions, start=1):
        if question.strip():  # Ensure the question is not empty
            answer = f"Answer to: {question}"  # Replace with your answer logic
            sheet.update_cell(i, 2, answer)  # Write the answer in the second column
