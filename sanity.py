from gsheet_access import *
from db_access import *
from my_logs import *

TIMER = MyTimer()


def get_sql_queries():
    sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.BENCHMARK)

    # Get the SQL from the Google Sheet
    queries = sheet.col_values(2)  # Get all values from the second column
    return queries


def iterate_queries(queries):
    sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.BENCHMARK)
    # Iterate over the questions and write answers in the second column
    # for question in questions:
    MyLogs.LOGS.write_line(f"START RUN AT: {TIMER.now()}")
    for i, query in enumerate(queries, start=1):
        if i > 1 and query.strip():
            MyLogs.LOGS.write_line(f"Executing Query: {query}")

            # Execute the query on Redshift
            result_df = run_sql_query(query)
            write_df_to_cell(sheet, i, 3, result_df)  # Write the answer in the third column


# ---------------------------
# Main Execution Flow
# ---------------------------
def run_sanity():
    queries = get_sql_queries()
    iterate_queries(queries)


def main():
    # File to save the results
    ts = time.time()
    log_file = f"sanity-{ts}.log"
    err_file = f"sanity-{ts}.err"
    with MyLog(log_file) as logs, MyLog(err_file) as errors:
        MyLogs.LOGS = logs
        MyLogs.ERRORS = errors
        run_sanity()


if __name__ == "__main__":
    main()
