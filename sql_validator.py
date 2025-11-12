from model_assistant import GeminiAssistant, ChatGPTAssistant, ClaudeAssistant
import os
import json
from dotenv import load_dotenv
from my_logs import MyLogs
from abc import ABC


class SQLValidator(ABC):
    PASS = "PASS"
    FAIL = "FAIL"

    def __init__(self):
        self.model = None
        self.response = None

    def validate(self, question, sql):
        if sql is None or question is None:
            result = "Invalid input, nothing to validate"
            explanation = "question or query are non-existent"
        else:
            input_json = {"question": question, "query": sql}
            input_str = json.dumps(input_json)
            structured_output = self.model.ask(input_str)
            result = structured_output["result"]
            explanation = structured_output["explanation"]
        MyLogs.LOGS.write_line("SQL Validation")
        # MyLogs.LOGS.write_line(f"{question}: {result}\n{sql}\n{explanation}")
        MyLogs.LOGS.write_line(f"{question}: {result}\n{explanation}")

        return result


class GeminiSQLValidator(SQLValidator):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        gemini_api_key = os.getenv('GEMINI_API_KEY')
        system_prompt_file = "sql-validator-prompt.txt"
        gemini_config_file = "sql-validator-gemini-config.json"
        self.model = GeminiAssistant(gemini_api_key, system_prompt_file, gemini_config_file)


class ChatGPTSQLValidator(SQLValidator):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        openai_api_key = os.getenv('OPENAI_API_KEY')
        system_prompt_file = "sql-validator-prompt.txt"
        config_file = "sql-validator-chatgpt-config.json"
        self.model = ChatGPTAssistant(openai_api_key, system_prompt_file, config_file)
        self.response = None


class ClaudeSQLValidator(SQLValidator):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        openai_api_key = os.getenv('ANTHROPIC_API_KEY')
        system_prompt_file = "sql-validator-prompt.txt"
        config_file = "sql-validator-anthropic-config.json"
        self.model = ClaudeAssistant(openai_api_key, system_prompt_file, config_file)
        self.response = None
