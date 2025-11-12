from nadav_handler import *
from query_handler import *
from sql_validator import *
from compare import *
from sql_compare import *


# Run benchmark using openai api to call the ChatGPT QueryHandler and compare to
# Gemini Query Handler
# Gemini SQL Validator
# Sanity (run expected SQL against the DB)
def benchmark_query_handler():
    # query_handler = ClaudeQueryHandler()
    # query_handler = ChatGPTQueryHandler()
    query_handler = O1QueryHandler()
    # query_handler = GeminiQueryHandler()
    validator = GeminiCompare()
    # validator = ClaudeCompare()
    # sql_validator = ClaudeSQLValidator()
    sql_validator = GeminiSQLValidator()
    # sql_validator = ChatGPTSQLValidator()
    sql_compare = GeminiSQLCompare()
    timer = MyTimer()

    # The logic in this method is dependent on the format of the google sheet
    sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.BENCHMARK)
    # Get all values from the sheet
    data = sheet.get_all_values()

    # Iterate over the questions and write answers in the target column
    # for question in questions:
    # for i, question in enumerate(questions, start=1):
    for i, row in enumerate(data, start=1):
        # 0: checkbox
        # 1: Sanity Questions
        # 2: SQL Reference
        # 3: Sanity Answer
        # 4: Nadav Answer
        # 5: Gemini Answer
        # 6: N (time)
        # 7: G (time)
        # 8: Sanity	(validity check)
        # 9: SQL	(validity check)
        # 10: NvG	(validity check)

        if i > 1:
            ask_is_true = row[0] == "TRUE"  # column index starts at 0
            question = row[1]
            ref_sql = row[2]

            if ask_is_true and question.strip():
                # Ask ChatGPT
                timer.start()
                chatgpt_answer = query_handler.ask(question)
                write_df_to_cell(sheet, i, 5, chatgpt_answer.data)  # column index start at 1
                sheet.update_cell(i, 7, timer.end())

                # Sanity check: compare ChatGPT to reference
                ref_answer = run_sql_query(ref_sql)
                write_df_to_cell(sheet, i, 4, ref_answer)  # column index start at 1
                sanity = validator.compare(chatgpt_answer.data, ref_answer)
                sheet.update_cell(i, 9, sanity)

                # Ask Gemini
                # timer.start()
                # gemini_answer = gemini.ask(question)
                # write_df_to_cell(sheet, i, 6, gemini_answer.data)  # column index starts at 1
                # sheet.update_cell(i, 8, timer.end())

                # Compare Nadav vs Gemini
                # status = validator.compare(chatgpt_answer.data, gemini_answer.data)
                # sheet.update_cell(i, 11, status)  # column index start at 1

                MyLogs.LOGS.write_line(f"{i} - {question}")
                if chatgpt_answer.error is not None:
                    MyLogs.LOGS.write_line(chatgpt_answer.error)
                MyLogs.LOGS.write_line(f"Rephrased as: {chatgpt_answer.question}")
                MyLogs.LOGS.write_line(f"Ref Data: {ref_answer.to_csv()}")
                MyLogs.LOGS.write_line(f"Data: {chatgpt_answer.data.to_csv()}")
                MyLogs.LOGS.write_line(f"Comparison: {sanity}")
                MyLogs.LOGS.write_line(f"Ref SQL: {ref_sql}")
                MyLogs.LOGS.write_line(f"SQL: {chatgpt_answer.sql}")

                # Validate Nadav SQL using Gemini
                sql_result = sql_validator.validate(chatgpt_answer.question, chatgpt_answer.sql)
                # sql_result = sql_compare.validate(chatgpt_answer.question, ref_sql, chatgpt_answer.sql)
                sheet.update_cell(i, 10, sql_result)  # column index start at 1
                MyLogs.LOGS.write_separator()


#######################################################################################################################
#######################################################################################################################
# Run benchmark using selenium to activate Nadav and compare to
# Gemini Query Handler
# Gemini SQL Validator
# Sanity (run expected SQL against the DB)
# This method no longer matches the structure of the spreadsheet
# This method does not contain all the comparisons
# But it does provide a good example of how to use the NadavHandler class
def benchmark_nadav():
    nadav = NadavHandler(CHATBOT_PROD_URL)
    validator = GeminiCompare()
    sql_validator = GeminiSQLValidator()

    # The logic in this method is dependent on the format of the google sheet
    sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.BENCHMARK)
    # Get all values from the sheet
    data = sheet.get_all_values()

    # Iterate over the questions and write answers in the target column
    # for question in questions:
    # for i, question in enumerate(questions, start=1):
    for i, row in enumerate(data, start=1):
        question = ""
        skip = False
        ref_sql = ""

        if i > 1:
            question = row[0]  # column index starts at 0
            timing = row[4]
            ref_sql = row[1]

            if timing.strip() and timing != "Error" and timing != "Exception":
                skip = True

        if question.strip() and not skip:  # Ensure the question is not empty
            # answer = f"Answer to: {question}"  # Replace with your answer logic
            answer = nadav.safe_ask(question, i)
            if len(answer.dataset) < 256000:
                sheet.update_cell(i, 4, answer.dataset)  # column index start at 1
            sheet.update_cell(i, 5, answer.time)  # column index start at 1
            ref_answer = run_sql_query(ref_sql)
            sheet.update_cell(i, 3, ref_answer)  # column index start at 1
            result = validator.compare(answer.dataset, ref_answer)
            MyLogs.LOGS.write_line(f"Sanity: {result}")
            sheet.update_cell(i, 6, result)  # column index start at 1
            sql_result = sql_validator.validate(question, answer.sql)
            MyLogs.LOGS.write_line(f"Validate SQL: {result}")
            sheet.update_cell(i, 7, sql_result)  # column index start at 1
            MyLogs.LOGS.write_separator()

    nadav.quit()


# Use Gemini to compare Nadav answers to Gemini answers
# Might have to make a few corrections because of changes in the format of the responses
def benchmark_nadav_vs_gemini():
    nadav = NadavHandler(CHATBOT_PROD_URL)
    gemini = GeminiQueryHandler()
    validator = GeminiCompare()

    # The logic in this method is dependent on the format of the google sheet
    sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.COMPETE)
    # Get all values from the sheet
    data = sheet.get_all_values()

    TIMER = MyTimer()

    # Iterate over the questions and write answers in the target column
    # for question in questions:
    # for i, question in enumerate(questions, start=1):
    for i, row in enumerate(data, start=1):

        if i > 1:
            ask_is_true = row[0] == "TRUE"  # column index starts at 0
            question = row[1]

            if ask_is_true:
                # Ask Nadav
                TIMER.start()
                nadav_answer = nadav.safe_ask(question, i)
                sheet.update_cell(i, 3, nadav_answer.dataset)  # column index start at 1
                sheet.update_cell(i, 5, TIMER.end())

                # Ask Gemini
                TIMER.start()
                gemini_answer = gemini.ask(question)
                write_df_to_cell(sheet, i, 4, gemini_answer)  # column index starts at 1
                sheet.update_cell(i, 6, TIMER.end())
                MyLogs.LOGS.write_line(gemini_answer.to_csv())

                # Compare
                status = validator.compare(nadav_answer.dataset, gemini_answer)
                MyLogs.LOGS.write_line(f"Sanity: {status}")
                sheet.update_cell(i, 7, status)  # column index start at 1

    nadav.quit()


def compare_answers():
    # validator = GeminiCompare()
    validator = ClaudeCompare()
    timer = MyTimer()

    # The logic in this method is dependent on the format of the google sheet
    sheet = get_google_sheet(MyWorkbooks.SANITY, MySheets.BENCHMARK)
    # Get all values from the sheet
    data = sheet.get_all_values()

    # Iterate over the questions and write answers in the target column
    # for question in questions:
    # for i, question in enumerate(questions, start=1):
    for i, row in enumerate(data, start=1):
        # 0: checkbox
        # 1: Sanity Questions
        # 2: SQL Reference
        # 3: Sanity Answer
        # 4: Nadav Answer
        # 5: Gemini Answer
        # 6: N (time)
        # 7: G (time)
        # 8: Sanity	(validity check)
        # 9: SQL	(validity check)
        # 10: NvG	(validity check)

        if i > 1:
            ask_is_true = row[0] == "TRUE"  # column index starts at 0
            question = row[1]
            ref_answer = row[3]
            answer = row[4]

            if ask_is_true and question.strip():
                # Ask ChatGPT
                timer.start()

                # Sanity check: compare ChatGPT to reference
                sanity = validator.compare(answer, ref_answer)
                sheet.update_cell(i, 9, sanity)

                MyLogs.LOGS.write_line(f"{i} - {question}")
                MyLogs.LOGS.write_line(f"Ref Data: {ref_answer}")
                MyLogs.LOGS.write_line(f"Data: {answer}")
                MyLogs.LOGS.write_line(f"Comparison: {sanity}")
                MyLogs.LOGS.write_separator()


def compare_sql():
    sql_validator = GeminiSQLCompare()
    # sql_validator = ChatGPTSQLValidator()
    # sql_validator = ClaudeSQLValidator()

    question = "What were the total installs for the apps Alien Invasion: RPG Idle Space, Lamar - Idle Vlogger and Bus Frenzy : Station Shuffle over the last 7 days?"
    ref_sql = "SELECT app_name, SUM(COALESCE(installs, 0)) as total_installs  FROM public.ai_roas  WHERE (LOWER(app_name) LIKE '%alien%'      OR LOWER(app_name) LIKE '%lamar%'      OR LOWER(app_name) LIKE '%bus frenzy%') AND install_date >= CURRENT_DATE - INTERVAL '7 days' GROUP BY app_name ORDER BY total_installs DESC;"
    sql = "SELECT app_name, SUM(COALESCE(installs, 0)) as total_installs  FROM public.ai_roas  WHERE (LOWER(app_name) LIKE '%alien%'      OR LOWER(app_name) LIKE '%lamar%'      OR LOWER(app_name) LIKE '%bus frenzy%') AND install_date >= CURRENT_DATE - INTERVAL '7 days' GROUP BY app_name ORDER BY total_installs DESC;"
    result = sql_validator.validate(question, ref_sql, sql)
    MyLogs.LOGS.write_line(result)

    question = "Which were the top 5 sources_of_traffic with the highest predicted profit D0 based (predicted_revenue_d0 - cost) for the app Lamar - Idle Vlogger on ios in the last 7 days?"
    ref_sql = "SELECT      source_of_traffic,     SUM(COALESCE(predicted_revenue_d0, 0) - COALESCE(cost, 0)) AS predicted_profit_d0 FROM public.ai_roas  WHERE LOWER(app_name) LIKE '%lamar%'      AND LOWER(store_name) = 'ios'     AND install_date >= CURRENT_DATE - INTERVAL '7 days'     AND LOWER(source_of_traffic) != 'na' GROUP BY source_of_traffic ORDER BY predicted_profit_d0 DESC  LIMIT 5;"
    sql = "SELECT source_of_traffic, SUM(COALESCE(predicted_revenue_d0, 0)) - SUM(COALESCE(cost, 0)) AS predicted_profit_d0  FROM public.ai_roas WHERE LOWER(app_name) LIKE '%lamar%' AND LOWER(store_name) = 'ios' AND install_date >= CURRENT_DATE - INTERVAL '7 days' GROUP BY source_of_traffic ORDER BY predicted_profit_d0 DESC LIMIT 5;"
    result = sql_validator.validate(question, ref_sql, sql)
    MyLogs.LOGS.write_line(result)
