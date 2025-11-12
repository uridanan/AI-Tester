from model_assistant import GeminiAssistant, ClaudeAssistant
from gsheet_access import *
from dotenv import load_dotenv
import os
import json
from my_logs import *
from abc import ABC


TIMER = MyTimer()


class Compare(ABC):
    YES = "MATCH"
    NO = "MISMATCH"
    PASS = "PASS"
    FAIL = "FAIL"

    def __init__(self):
        self.model = None

    def compare(self, input1, input2):
        question = f"Input 1:\n---\n{input1}\n---\nInput 2:\n---\n{input2}\n---"
        structured_output = self.model.ask(question)
        result = structured_output["result"]
        # MyLogs.LOGS.write_line(question)
        # MyLogs.LOGS.write_line(result)

        if result == Compare.YES:
            return Compare.PASS
        else:
            return Compare.FAIL


class GeminiCompare(Compare):

    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        api_key = os.getenv('GEMINI_API_KEY')
        system_prompt_file = "compare-system-prompt.txt"
        config_file = "compare-gemini-config.json"
        self.model = GeminiAssistant(api_key, system_prompt_file, config_file)


class ClaudeCompare(Compare):

    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        api_key = os.getenv('ANTHROPIC_API_KEY')
        system_prompt_file = "compare-system-prompt.txt"
        config_file = "compare-anthropic-config.json"
        self.model = ClaudeAssistant(api_key, system_prompt_file, config_file)
