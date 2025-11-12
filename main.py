from benchmarks import *
from debug import *

# TODO
# Create a menu to call the various options


def main():
    # File to save the results
    ts = time.time()
    log_file = f"benchmark.log"
    err_file = f"benchmark.err"
    with MyLog(log_file) as logs, MyLog(err_file) as errors:
        MyLogs.LOGS = logs
        MyLogs.ERRORS = errors
        benchmark_query_handler()
        # compare_answers()
        # debug_compare()
        # compare_sql()


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
