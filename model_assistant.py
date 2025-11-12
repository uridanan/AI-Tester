import json
from abc import ABC, abstractmethod
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content
import openai
from anthropic import Anthropic


class ModelAssistant(ABC):
    def __init__(self, api_key, system_file, config_file):
        self.API_KEY = api_key
        self.system_file = system_file
        self.config_file = config_file
        self.model = None
        self.conversation_history = []  # ChatGPT uses this to store the system prompt
        self.system_prompt = None
        self.config = None
        self.setup()

    @abstractmethod
    def setup(self):
        pass

    @staticmethod
    def load_file(file_path):
        with open(file_path, "r") as file:
            file_content = file.read()
        return file_content

    def load_system_prompt(self):
        self.system_prompt = ModelAssistant.load_file(self.system_file)
        return self.system_prompt

    def load_model_config(self):
        file_content = ModelAssistant.load_file(self.config_file)
        self.config = json.loads(file_content)
        return self.config

    @abstractmethod
    def ask(self, question):
        pass

    @staticmethod
    def handle_exception(err):
        structured_output = {"error": str(err)}
        return structured_output


class GeminiAssistant(ModelAssistant):
    def setup(self):
        if self.model is None:
            genai.configure(api_key=self.API_KEY)
            self.load_system_prompt()
            self.load_model_config()

            # Create the model
            generation_config = {
                "temperature": self.config["temperature"],
                "top_p": self.config["top_p"],
                "top_k": self.config["top_k"],
                "max_output_tokens": self.config["max_output_tokens"],
                "response_schema": content.Schema(
                    type=content.Type.OBJECT,
                    enum=[],
                    required=self.config["response_schema_properties"],
                    properties={
                        name: content.Schema(type=content.Type.STRING) for name in self.config["response_schema_properties"]
                    },
                  ),
                "response_mime_type": "application/json",
            }

            self.model = genai.GenerativeModel(
                model_name=self.config["model_name"],
                generation_config=generation_config,
                system_instruction=self.system_prompt,
            )
        return self.model

    def ask(self, question):
        chat_session = self.model.start_chat()
        response = chat_session.send_message(question)
        # if len(response.text) < 256000:
        try:
            structured_output = json.loads(response.text)
        except Exception as err:
            structured_output = ModelAssistant.handle_exception(err)

        return structured_output


class ChatGPTAssistant(ModelAssistant):
    def setup(self):
        """
        Initializes the assistant with an API key, a model name, and an optional system prompt.

        :param api_key: Your OpenAI API key.
        :param model: The model to use (e.g., "gpt-3.5-turbo", "gpt-4", etc.).
        :param system_prompt: Optional system-level instructions for the assistant.
        """
        self.load_system_prompt()
        self.load_model_config()
        # self.model = OpenAI()  # client

        # If you have an initial system prompt, add it to the conversation
        # if system_prompt:
        #     self.conversation_history.append(
        #         {"role": "system", "content": system_prompt}
        #     )

    def get_schema(self):
        schema = {
            "type": "object",
            "properties": {name: {"type": "string"} for name in self.config["response_schema_properties"]},
            "required": self.config["response_schema_properties"]
        }
        return  schema

    def ask(self, question):
        # Add the user prompt to the system prompt
        # We are not interested at this point in remembering the whole conversation, only the system prompt
        # conversation = self.conversation_history
        conversation = []
        if self.system_prompt:
            conversation.append(
                {"role": "system", "content": self.system_prompt}
            )
        conversation.append({"role": "user", "content": question})

        # Call the OpenAI ChatCompletion endpoint
        response = openai.chat.completions.create(
            model=self.config["model_name"],
            messages=conversation,
            temperature=self.config["temperature"],
            top_p=self.config["top_p"],
            response_format={"type": "json_object"}
        )

        # Extract the assistant's message from the response
        assistant_message = response.choices[0].message.content

        # Add the assistant message to the conversation
        # self.conversation_history.append({"role": "assistant", "content": assistant_message})
        # return assistant_message

        try:
            structured_output = json.loads(assistant_message)
        except Exception as err:
            structured_output = ModelAssistant.handle_exception(err)

        return structured_output

    def reset_conversation(self, system_prompt: str = None):
        """
        Clears the conversation history. Optionally sets a new system prompt.

        :param system_prompt: A new system prompt to start the conversation.
        """
        self.conversation_history = []
        if system_prompt:
            self.conversation_history.append(
                {"role": "system", "content": system_prompt}
            )


class O1Assistant(ModelAssistant):
    def setup(self):
        """
        Initializes the assistant with an API key, a model name, and an optional system prompt.

        :param api_key: Your OpenAI API key.
        :param model: The model to use (e.g., "gpt-3.5-turbo", "gpt-4", etc.).
        :param system_prompt: Optional system-level instructions for the assistant.
        """
        self.load_system_prompt()
        self.load_model_config()
        # self.model = OpenAI()  # client

        # If you have an initial system prompt, add it to the conversation
        # if system_prompt:
        #     self.conversation_history.append(
        #         {"role": "system", "content": system_prompt}
        #     )

    def get_schema(self):
        schema = {
            "type": "object",
            "properties": {name: {"type": "string"} for name in self.config["response_schema_properties"]},
            "required": self.config["response_schema_properties"]
        }
        return  schema

    def ask(self, question):
        # Add the user prompt to the system prompt
        # We are not interested at this point in remembering the whole conversation, only the system prompt
        # conversation = self.conversation_history
        model = "o3-mini"
        reasoning_effort = "medium"

        conversation = []
        if self.system_prompt:
            conversation.append(
                {"role": "developer", "content": self.system_prompt}
            )
        conversation.append({"role": "user", "content": question})

        try:
            # Make the API call
            response = openai.chat.completions.create(
                model=self.config["model_name"],
                messages=conversation,
                # temperature=0.3,  # Adjust creativity level
                max_tokens=500,  # Adjust response length
                # reasoning_effort=reasoning_effort  # Control reasoning depth
                response_format={"type": "json_object"}
                # response_format={"type": "json_schema", "json_schema": self.get_schema()}
            )
            # Extract the assistant's message from the response
            assistant_message = response.choices[0].message.content
        except Exception as e:
            assistant_message = f"An error occurred: {e}"

        # Add the assistant message to the conversation
        # self.conversation_history.append({"role": "assistant", "content": assistant_message})
        # return assistant_message
        try:
            structured_output = json.loads(assistant_message)
        except Exception as err:
            structured_output = ModelAssistant.handle_exception(err)

        return structured_output

    def reset_conversation(self, system_prompt: str = None):
        """
        Clears the conversation history. Optionally sets a new system prompt.

        :param system_prompt: A new system prompt to start the conversation.
        """
        self.conversation_history = []
        if system_prompt:
            self.conversation_history.append(
                {"role": "developer", "content": system_prompt}
            )


class ClaudeAssistant(ModelAssistant):
    def setup(self):
        self.load_system_prompt()
        self.load_model_config()
        self.model = Anthropic(api_key=self.API_KEY)
        return self.model

    def ask(self, question):

        # Create a message with a system prompt
        message = self.model.messages.create(
            model=self.config["model_name"],
            max_tokens=self.config["max_output_tokens"],
            system=self.system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": question
                }
            ]
        )
        # print(message.content)
        response = ClaudeAssistant.remove_control_chars(message.content[0].text)
        try:
            structured_output = json.loads(response)
        except Exception as err:
            structured_output = ModelAssistant.handle_exception(err)

        return structured_output

    @staticmethod
    def remove_control_chars(text):
        # Remove all control characters except newline and tab
        # return ''.join(char for char in text if char >= ' ' or char in '\n\t')
        # return ''.join(char for char in text if char >= ' ')
        return ''.join(' ' if char < ' ' else char for char in text)
