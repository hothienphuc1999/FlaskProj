from datetime import datetime

def convert_date(date, format=""):
    d = datetime.strptime(date, "%Y-%m-%d").date()
    if (format == ""):
        return d
    else:
        return d.strftime(format)

def get_week(date, shift=0):
    d = convert_date(date)
    result = d.isocalendar()[1]
    return result+shift