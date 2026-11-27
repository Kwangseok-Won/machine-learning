# English rewrite of the class version of src/05-ros2-basics/책환경.sh (course repo commit 5503f20)
# Common settings that every run block in this chapter loads first
# Print logs as "[level] [node name]: message", leaving out the timestamp that changes on every run
export RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"
# Send logs to standard output like print, and flush print at once so the order does not get mixed
export RCUTILS_LOGGING_USE_STDOUT=1
export PYTHONUNBUFFERED=1

# Start a command in the background. Background jobs in a script are set to ignore the Ctrl+C signal (SIGINT),
# so undo that before starting it; then a later kill -INT ends it cleanly, as if Ctrl+C were pressed
run_bg() {
    python3 -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); os.execvp(sys.argv[1], sys.argv[1:])' "$@" &
}
