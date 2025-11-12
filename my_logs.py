import time
import logging


# Configure logging
logging.basicConfig(
    filename='nadav_sanity.log',
    level=logging.INFO,
    format='%(asctime)s:%(levelname)s:%(message)s'
)


# Replace print statements with logging
e = "Error"
logging.info("Authenticated with Google Sheets successfully.")
logging.error(f"Failed to read queries: {e}")


class LogType:
    CONSOLE = 'console'
    FILE = 'file'


class LogMode:
    APPEND = 'a'
    OVERWRITE = 'w'


class MyLogs:
    LOGS = None
    ERRORS = None


class MyLog:
    def __init__(self, filename, mode=LogMode.OVERWRITE):
        self.filename = filename
        self.mode = mode
        self.file = None
        self.start_time = None

    def __enter__(self):
        self.file = open(self.filename, self.mode)
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.file:
            self.file.close()

    def write_line(self, text):
        if self.file:
            self.file.write(text + '\n')
        print(text)

    def write_separator(self, lines=1):
        sep = "################################################################################"
        for i in range(lines):
            self.write_line(sep)

    def new_line(self):
        self.write_line('')

    def write_lines(self, lines):
        if self.file:
            self.file.writelines([line + '\n' for line in lines])
        for line in lines:
            print(line)


class MyTimer:
    def __init__(self):
        self.start_time = None

    def now(self):
        timestamp = time.time()
        formatted_time = f"{time.strftime("%H:%M:%S", time.gmtime(timestamp))}"
        return formatted_time

    def start(self):
        self.start_time = time.time()
        return self.start_time

    def end(self):
        end_time = time.time()
        time_taken = end_time - self.start_time
        formatted_time = f"{time.strftime("%H:%M:%S", time.gmtime(time_taken))}"
        return formatted_time


# Example Usage:
def test():
    with MyLog('test-compare.txt') as file_handler:
        file_handler.write_line('First line')
        file_handler.new_line()
        file_handler.write_lines(['Second line', 'Third line'])
