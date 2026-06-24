from datetime import datetime

def normalize_date(date_str: str) -> str:
    if not date_str:
        raise ValueError("Empty date string")
        
    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%d/%m/%Y",
        "%Y/%m/%d",
        "%Y.%m.%d"
    ]
    
    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_str, fmt)
            return parsed_date.strftime("%Y-%m-%d")
        except ValueError:
            continue
            
    raise ValueError(f"Time data '{date_str}' does not match any known formats.")
