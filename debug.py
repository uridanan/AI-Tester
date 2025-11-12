from gsheet_access import *
import sanity
import json
from sql_validator import GeminiSQLValidator
from compare import GeminiCompare
from query_handler import GeminiQueryHandler


def test_sql_validator():
    gemini = GeminiSQLValidator()
    with open("test-sql.txt", "r") as file:
        file_text = file.read()
        questions = file_text.split("***")
        for q in questions:
            input_json = json.loads(q)
            ret_val = gemini.validate(input_json["question"], input_json["query"])


def test_parse_response():
    with open("query-handler-response.txt", "r") as file:
        clean_json = file.read()

        # Parse the JSON string into a Python dictionary
        data = json.loads(clean_json)

        # Access specific fields
        error = data["error"]
        rephrased_question = data["rephrased_question"]
        sql_query = data["sql_query"]


def test():
    gemini_validate = GeminiCompare()
    with open("test.txt", "r") as file:
        file_text = file.read()
        questions = file_text.split("***")
        for q in questions:
            ret_val = gemini_validate.model.ask(q)
            print(ret_val)


def debug_compare():
    gemini = GeminiCompare()
    with open("test-compare.txt", "r") as file:
        file_text = file.read()
        inputs = file_text.split("---")
        ret_val = gemini.compare(inputs[0], inputs[1])
        print(ret_val)




