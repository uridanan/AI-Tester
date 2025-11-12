from abc import ABC
from db_access import run_sql_query
import os
from dotenv import load_dotenv
from model_assistant import ChatGPTAssistant, GeminiAssistant, O1Assistant, ClaudeAssistant


class QueryHandlerResponse:
    def __init__(self, sql, data, question, error=None):
        self.sql = sql
        self.data = data
        self.question = question
        self.error = error


class QueryHandler(ABC):
    def __init__(self):
        self.model = None
        self.response = None

    def ask(self, question):
        self.response = None
        self.response = self.model.ask(question)
        sql = None
        rephrased_question = None

        try:
            error = self.response["error"]
            sql = self.response["sql_query"]
            rephrased_question = self.response["rephrased_question"]
        except Exception as err:
            error = str(err)

        # MyLogs.LOGS.write_separator()
        # if rephrased_question is not None:
        #     MyLogs.LOGS.write_line(rephrased_question)
        # if sql is not None:
        #     MyLogs.LOGS.write_line(sql)
        # if error is not None:
        #     MyLogs.LOGS.write_line(error)

        result_df = run_sql_query(sql)
        answer = QueryHandlerResponse(sql, result_df, rephrased_question, error)
        return answer


class ChatGPTQueryHandler(QueryHandler):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        openai_api_key = os.getenv('OPENAI_API_KEY')
        system_prompt_file = "query-handler-system-prompt.txt"
        config_file = "query-handler-chatgpt-config.json"
        self.model = ChatGPTAssistant(openai_api_key, system_prompt_file, config_file)
        self.response = None


class O1QueryHandler(QueryHandler):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        api_key = os.getenv('OPENAI_API_KEY')
        system_prompt_file = "query-handler-system-prompt.txt"
        config_file = "query-handler-chatgpt-config.json"
        self.model = O1Assistant(api_key, system_prompt_file, config_file)
        self.response = None


class GeminiQueryHandler(QueryHandler):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        api_key = os.getenv('GEMINI_API_KEY')
        system_prompt_file = "query-handler-system-prompt.txt"
        config_file = "query-handler-gemini-config.json"
        self.model = GeminiAssistant(api_key, system_prompt_file, config_file)
        self.response = None


class ClaudeQueryHandler(QueryHandler):
    def __init__(self):
        super().__init__()
        load_dotenv()  # e.g., '1aBcD2EfgHiJ3kLMnoPQR4sTuvW5xYz'
        api_key = os.getenv('ANTHROPIC_API_KEY')
        system_prompt_file = "query-handler-system-prompt.txt"
        config_file = "query-handler-anthropic-config.json"
        self.model = ClaudeAssistant(api_key, system_prompt_file, config_file)
        self.response = None