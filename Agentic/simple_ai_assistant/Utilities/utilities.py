import os

START_SEQUENCE="\033[90m" #ANSI escape code for grey text
END_SEQUENCE="\033[0m" #ANSI escape code to reset text color or else entire will be printed with above

def log(text):
    if os.getenv("DEBUG")=="True":
        print(f" {START_SEQUENCE}{text}{END_SEQUENCE}")