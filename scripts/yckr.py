import os
import sys

from TaskDatabase import TaskDatabase
from YckrCommand import YckrCommand

if __name__ == "__main__":
    os.environ["TASK_DATABASE"] = TaskDatabase.prepare(sys.argv[1])
    command = YckrCommand.build(sys.argv[2:])
    os.execvp(command[0], command)
