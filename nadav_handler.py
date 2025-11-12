from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from compare import *

# URL of your chatbot
CHATBOT_PROD_URL = "https://nadav.crazylabs.com"
CHATBOT_DEV_URL = "https://nadav.data.ttpsdk.info/"
TIMER = MyTimer()

# Chrome Profile to ensure the right user is logged in
# CHROME_USER_PROFILE = "/Users/urid/Library/Application Support/Google/Chrome/Default"

# Path to your browser driver (e.g., ChromeDriver)
# DRIVER_PATH = "/opt/homebrew/bin/chromedriver"


class MyAnswer:
    def __init__(self, index):
        self.question = ""
        self.index = index
        self.response = ""
        self.sql = ""
        self.dataset = ""
        self.error = ""
        self.time = None

    def is_error(self):
        return len(self.error) > 0


class NadavHandler:
    def __init__(self, url):
        self.driver = None
        self.URL = url
        self.messages = None
        self.setup()

    def setup(self):
        # Chrome Profile to ensure the right user is logged in
        chrome_user_profile = "/Users/urid/Library/Application Support/Google/Chrome/Default"
        # Path to your browser driver (e.g., ChromeDriver)
        driver_path = "/opt/homebrew/bin/chromedriver"

        # Chrome Options
        options = Options()
        options.add_argument(f"--user-data-dir={chrome_user_profile}")   # Use the Chrome profile directory
        options.add_argument("--profile-directory=Default")       # Specify the specific profile (e.g., Default, Profile 1)
        # Once detached, selenium is unable to start another session until you kill Chrome
        # options.add_experimental_option("detach", True)

        # Initialize WebDriver
        self.driver = webdriver.Chrome(service=Service(driver_path), options=options)

        # Open the browser
        self.driver.get(self.URL)

        # Allow time for login
        time.sleep(5)

        MyLogs.LOGS.write_line("**********Start Session**********")

    def quit(self):
        # Close the browser
        input("Press Enter to close the browser...")
        self.driver.quit()
        MyLogs.LOGS.write_line("**********Quit Session**********")

    def start_new_chat(self):
        MyLogs.LOGS.write_line("Start new chat")
        new_chat_button_id = "new-chat-button"
        try:
            new_chat_button = self.driver.find_element(By.ID, new_chat_button_id)
            new_chat_button.click()

            confirm_button = WebDriverWait(self.driver, 30).until(
                lambda d: d.find_element(By.ID, "confirm")
            )
            confirm_button.click()

        except Exception as err:
            err_msg = err
            print(err_msg)

    def get_input_box(self):
        # Find the input box (adjust the selector as needed)
        # input_box = driver.find_element(By.ID, "chat-input")
        # Wait for the latest element with the class name to appear
        input_box = WebDriverWait(self.driver, 240).until(
            lambda d: d.find_element(By.ID, "chat-input")
        )
        return input_box

    def get_history_length(self):
        # task_done = "task-status-done"
        # task_failed = "task-status-failed"
        # check_count = len(driver.find_elements(By.CLASS_NAME, task_done))
        task = '.task-status-done, .task-status-failed'
        history_len = len(self.driver.find_elements(By.CSS_SELECTOR, task))
        return history_len

    def wait_for_answer(self, current_count):
        # When a new checkmark appears it means the answer is ready
        task = '.task-status-done, .task-status-failed'
        WebDriverWait(self.driver, 120).until(
            lambda d: len(self.driver.find_elements(By.CSS_SELECTOR, task)) > current_count
        )

    def expand(self):
        # Find the latest SQL element
        sql_expand = self.driver.find_elements(By.ID, "step-Querying data")
        if len(sql_expand) > 0:
            sql_button = sql_expand[-1]
            sql_button.click()

        # Sometimes there is a second expand button hiding the result set
        sql_expand = self.driver.find_elements("css selector", "[aria-label='Expand']")
        if len(sql_expand) > 0:
            sql_button = sql_expand[-1]
            sql_button.click()

    def get_sql(self):
        # code = driver.find_elements(By.CSS_SELECTOR, "code")
        queries = self.driver.find_elements(By.CLASS_NAME, "language-sql")
        if len(queries) > 0:
            sql = queries[-1].text
        else:
            sql = ""
        return sql

    def get_dataset(self):
        result_sets = self.driver.find_elements(By.CLASS_NAME, "MuiTable-root")
        if len(result_sets) > 0:
            dataset = result_sets[-1].text
        else:
            dataset = ""
        return dataset

    def get_response(self):
        # Find the messages in thread
        # Save the messages for re-use in error handling
        self.messages = self.driver.find_elements(By.CLASS_NAME, "message-content")
        message = self.messages[-1]
        if message.text.startswith("View Full-Screen Chart"):
            message = self.messages[-2]
        response = message.text
        return response

    def get_question_from_history(self):
        question_history = self.driver.find_elements(By.CSS_SELECTOR, "li")[-1]
        question = f"{question_history.text.split('\n')[1]}"
        return question

    def handle_error(self, answer_record):
        # Messages were saved when processing response
        message = answer_record.response
        if message.startswith("Error"):
            answer_record.response = "Error"
            answer_record.error = message
            answer_record.sql = self.messages[-2].text
            answer_record.time = "Error"

    def log_answer(self, answer_record):
        # Write the result to the file
        if answer_record.is_error():
            MyLogs.ERRORS.write_line(f"{TIMER.now()} - {answer_record.index} - {answer_record.question}")
            MyLogs.ERRORS.write_line(f"{answer_record.sql}")
            MyLogs.ERRORS.write_line(f"{answer_record.response}")
            MyLogs.ERRORS.write_line(f"{answer_record.error}")
            MyLogs.ERRORS.write_separator()
        else:
            MyLogs.LOGS.write_line(f"{answer_record.time} - {answer_record.index} - {answer_record.question}")
            MyLogs.LOGS.write_line(f"{answer_record.sql}")
            MyLogs.LOGS.write_line(f"{answer_record.response}")
            MyLogs.LOGS.write_separator()

    def handle_exception(self, answer_record, question, err):
        answer_record.question = question
        answer_record.response = "Exception"
        answer_record.time = "Exception"
        answer_record.error = self.get_exception_message(err)

    def get_exception_message(self, err):
        msg = str(err)
        lines = msg.splitlines(False)
        e_msg = lines[0]
        return e_msg

    def ask(self, question, index=0):
        answer_record = MyAnswer(index)
        try:
            # Find the input box (adjust the selector as needed)
            # input_box = driver.find_element(By.ID, "chat-input")
            # Wait for the latest element with the class name to appear
            input_box = self.get_input_box()

            # Count number of checkmarks in the thread history, in order to know when a new answer was added
            count_answers = self.get_history_length()

            # Send the question
            TIMER.start()
            # start_time = time.time()
            input_box.send_keys(question)
            input_box.send_keys(Keys.RETURN)

            self.wait_for_answer(count_answers)

            self.expand()

            answer_record.sql = self.get_sql()
            answer_record.dataset = self.get_dataset()
            answer_record.response = self.get_response()
            answer_record.question = self.get_question_from_history()
            answer_record.time = TIMER.end()
            self.handle_error(answer_record)

        except Exception as err:
            self.handle_exception(answer_record, question, err)

        self.log_answer(answer_record)
        return answer_record

    def safe_ask(self,question, i):
        answer = self.ask(question, i)
        if answer.time == "Exception":
            # UI Unresponsive
            # Start new thread and ask again
            time.sleep(30)
            self.start_new_chat()
            answer = self.ask(question, i)
        return answer
