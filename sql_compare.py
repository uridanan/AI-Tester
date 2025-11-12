from model_assistant import GeminiAssistant, ChatGPTAssistant, ClaudeAssistant
import os
import json
from dotenv import load_dotenv
from my_logs import MyLogs
from abc import ABC


class SQLCompare(ABC):
    PASS = "PASS"
    FAIL = "FAIL"

    def __init__(self):
        self.model = None
        self.response = None

    def validate(self, question, ref_sql, sql):
        if sql is None or ref_sql is None or question is None:
            result = "Invalid input, nothing to validate"
            explanation = "question or query are non-existent"
        else:
            input_json = {"question": question, "ref_sql": ref_sql, "sql": sql}
            input_str = json.dumps(input_json)
            structured_output = self.model.ask(input_str)
            result = structured_output["result"]
            explanation = structured_output["explanation"]
        MyLogs.LOGS.write_line("SQL Compare")
        # MyLogs.LOGS.write_line(f"{question}: {result}\n{sql}\n{explanation}")
        MyLogs.LOGS.write_line(f"{question}: {result}\n{explanation}")

        return result


class GeminiSQLCompare(SQLCompare):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        gemini_api_key = os.getenv('GEMINI_API_KEY')
        system_prompt_file = "sql-compare-prompt.txt"
        gemini_config_file = "sql-validator-gemini-config.json"
        self.model = GeminiAssistant(gemini_api_key, system_prompt_file, gemini_config_file)


class ChatGPTSQLCompare(SQLCompare):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        openai_api_key = os.getenv('OPENAI_API_KEY')
        system_prompt_file = "sql-compare-prompt.txt"
        config_file = "sql-validator-chatgpt-config.json"
        self.model = ChatGPTAssistant(openai_api_key, system_prompt_file, config_file)
        self.response = None


class ClaudeSQLCompare(SQLCompare):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        openai_api_key = os.getenv('ANTHROPIC_API_KEY')
        system_prompt_file = "sql-compare-prompt.txt"
        config_file = "sql-validator-anthropic-config.json"
        self.model = ClaudeAssistant(openai_api_key, system_prompt_file, config_file)
        self.response = None
