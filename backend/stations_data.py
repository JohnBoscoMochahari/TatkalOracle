"""
stations_data.py — Indian Railways Domain Database
Provides station metadata, train catalogs, zones, and festival calendar.
"""

# Major Indian Railway Stations present in dataset and national network
STATIONS = {
    "NDLS": {"code": "NDLS", "name": "New Delhi", "city": "New Delhi", "state": "Delhi", "zone": "NR"},
    "CSMT": {"code": "CSMT", "name": "Chhatrapati Shivaji Maharaj Terminus", "city": "Mumbai", "state": "Maharashtra", "zone": "CR"},
    "MMCT": {"code": "MMCT", "name": "Mumbai Central", "city": "Mumbai", "state": "Maharashtra", "zone": "WR"},
    "HWH":  {"code": "HWH",  "name": "Howrah Junction", "city": "Kolkata", "state": "West Bengal", "zone": "ER"},
    "SDAH": {"code": "SDAH", "name": "Sealdah", "city": "Kolkata", "state": "West Bengal", "zone": "ER"},
    "SBC":  {"code": "SBC",  "name": "KSR Bengaluru", "city": "Bengaluru", "state": "Karnataka", "zone": "SWR"},
    "SMVB": {"code": "SMVB", "name": "SMVT Bengaluru", "city": "Bengaluru", "state": "Karnataka", "zone": "SWR"},
    "MAS":  {"code": "MAS",  "name": "Chennai Central", "city": "Chennai", "state": "Tamil Nadu", "zone": "SR"},
    "SC":   {"code": "SC",   "name": "Secunderabad Junction", "city": "Hyderabad", "state": "Telangana", "zone": "SCR"},
    "HYB":  {"code": "HYB",  "name": "Hyderabad Deccan", "city": "Hyderabad", "state": "Telangana", "zone": "SCR"},
    "PNBE": {"code": "PNBE", "name": "Patna Junction", "city": "Patna", "state": "Bihar", "zone": "ECR"},
    "DNR":  {"code": "DNR",  "name": "Danapur", "city": "Patna", "state": "Bihar", "zone": "ECR"},
    "GHY":  {"code": "GHY",  "name": "Guwahati", "city": "Guwahati", "state": "Assam", "zone": "NFR"},
    "DBRG": {"code": "DBRG", "name": "Dibrugarh", "city": "Dibrugarh", "state": "Assam", "zone": "NFR"},
    "SCL":  {"code": "SCL",  "name": "Silchar", "city": "Silchar", "state": "Assam", "zone": "NFR"},
    "NJP":  {"code": "NJP",  "name": "New Jalpaiguri", "city": "Siliguri", "state": "West Bengal", "zone": "NFR"},
    "JP":   {"code": "JP",   "name": "Jaipur Junction", "city": "Jaipur", "state": "Rajasthan", "zone": "NWR"},
    "BPL":  {"code": "BPL",  "name": "Bhopal Junction", "city": "Bhopal", "state": "Madhya Pradesh", "zone": "WCR"},
    "BSB":  {"code": "BSB",  "name": "Varanasi Junction", "city": "Varanasi", "state": "Uttar Pradesh", "zone": "NR"},
    "PRYJ": {"code": "PRYJ", "name": "Prayagraj Junction", "city": "Prayagraj", "state": "Uttar Pradesh", "zone": "NCR"},
    "LKO":  {"code": "LKO",  "name": "Lucknow Charbagh", "city": "Lucknow", "state": "Uttar Pradesh", "zone": "NR"},
    "GKP":  {"code": "GKP",  "name": "Gorakhpur Junction", "city": "Gorakhpur", "state": "Uttar Pradesh", "zone": "NER"},
    "BBS":  {"code": "BBS",  "name": "Bhubaneswar", "city": "Bhubaneswar", "state": "Odisha", "zone": "ECoR"},
    "PURI": {"code": "PURI", "name": "Puri", "city": "Puri", "state": "Odisha", "zone": "ECoR"},
    "VSKP": {"code": "VSKP", "name": "Visakhapatnam Junction", "city": "Visakhapatnam", "state": "Andhra Pradesh", "zone": "ECoR"},
    "TATA": {"code": "TATA", "name": "Tatanagar Junction", "city": "Jamshedpur", "state": "Jharkhand", "zone": "SER"},
    "BSP":  {"code": "BSP",  "name": "Bilaspur Junction", "city": "Bilaspur", "state": "Chhattisgarh", "zone": "SECR"},
    "PUNE": {"code": "PUNE", "name": "Pune Junction", "city": "Pune", "state": "Maharashtra", "zone": "CR"},
    "MAO":  {"code": "MAO",  "name": "Madgaon Junction", "city": "Goa", "state": "Goa", "zone": "KRCL"},
    "UBL":  {"code": "UBL",  "name": "SSS Hubballi Junction", "city": "Hubballi", "state": "Karnataka", "zone": "SWR"},
    "ERS":  {"code": "ERS",  "name": "Ernakulam Junction", "city": "Kochi", "state": "Kerala", "zone": "SR"},
    "ADI":  {"code": "ADI",  "name": "Ahmedabad Junction", "city": "Ahmedabad", "state": "Gujarat", "zone": "WR"},
    "ASR":  {"code": "ASR",  "name": "Amritsar Junction", "city": "Amritsar", "state": "Punjab", "zone": "NR"},
    "JAT":  {"code": "JAT",  "name": "Jammu Tawi", "city": "Jammu", "state": "Jammu & Kashmir", "zone": "NR"},
    "NZM":  {"code": "NZM",  "name": "Hazrat Nizamuddin", "city": "New Delhi", "state": "Delhi", "zone": "NR"},
    "LTT":  {"code": "LTT",  "name": "Lokmanya Tilak Terminus", "city": "Mumbai", "state": "Maharashtra", "zone": "CR"}
}

# Real train catalogue from dataset
TRAINS = {
    "12002": {"number": "12002", "name": "Bhopal Shatabdi Express", "source": "BPL", "destination": "NDLS", "zone": "WCR", "distance_km": 701, "type": "Shatabdi"},
    "12985": {"number": "12985", "name": "Jaipur Double Decker Express", "source": "JP", "destination": "NDLS", "zone": "NWR", "distance_km": 303, "type": "Double Decker"},
    "12723": {"number": "12723", "name": "Telangana Express", "source": "SC", "destination": "NDLS", "zone": "SCR", "distance_km": 1677, "type": "Superfast"},
    "12301": {"number": "12301", "name": "Howrah Rajdhani Express", "source": "HWH", "destination": "NDLS", "zone": "ER", "distance_km": 1447, "type": "Rajdhani"},
    "12809": {"number": "12809", "name": "Howrah Mail", "source": "CSMT", "destination": "HWH", "zone": "CR", "distance_km": 1968, "type": "Mail"},
    "12441": {"number": "12441", "name": "Bilaspur Rajdhani Express", "source": "BSP", "destination": "NDLS", "zone": "SECR", "distance_km": 1505, "type": "Rajdhani"},
    "17392": {"number": "17392", "name": "Hubballi - Bengaluru Express", "source": "UBL", "destination": "SBC", "zone": "SWR", "distance_km": 469, "type": "Express"},
    "12727": {"number": "12727", "name": "Godavari Express", "source": "VSKP", "destination": "SC", "zone": "ECoR", "distance_km": 701, "type": "Superfast"},
    "12604": {"number": "12604", "name": "Chennai Express", "source": "HYB", "destination": "MAS", "zone": "SCR", "distance_km": 715, "type": "Superfast"},
    "12872": {"number": "12872", "name": "Ispat Express", "source": "TATA", "destination": "HWH", "zone": "SER", "distance_km": 250, "type": "Superfast"},
    "22823": {"number": "22823", "name": "Bhubaneswar Rajdhani Express", "source": "BBS", "destination": "NDLS", "zone": "ECoR", "distance_km": 1723, "type": "Rajdhani"},
    "12951": {"number": "12951", "name": "Mumbai Rajdhani Express", "source": "MMCT", "destination": "NDLS", "zone": "WR", "distance_km": 1384, "type": "Rajdhani"},
    "12051": {"number": "12051", "name": "Jan Shatabdi Express", "source": "CSMT", "destination": "MAO", "zone": "CR", "distance_km": 765, "type": "Jan Shatabdi"},
    "12864": {"number": "12864", "name": "SMVT Bengaluru - Howrah SF Express", "source": "SBC", "destination": "HWH", "zone": "SWR", "distance_km": 1955, "type": "Superfast"},
    "12007": {"number": "12007", "name": "Mysuru Shatabdi Express", "source": "MAS", "destination": "SBC", "zone": "SR", "distance_km": 362, "type": "Shatabdi"},
    "13176": {"number": "13176", "name": "Kanchanjungha Express", "source": "SCL", "destination": "SDAH", "zone": "NFR", "distance_km": 1360, "type": "Express"},
    "12343": {"number": "12343", "name": "Darjeeling Mail", "source": "SDAH", "destination": "NJP", "zone": "ER", "distance_km": 565, "type": "Mail"},
    "12346": {"number": "12346", "name": "Saraighat Express", "source": "GHY", "destination": "HWH", "zone": "NFR", "distance_km": 1015, "type": "Superfast"},
    "12309": {"number": "12309", "name": "Rajendra Nagar Rajdhani", "source": "PNBE", "destination": "NDLS", "zone": "ECR", "distance_km": 1001, "type": "Rajdhani"},
    "12510": {"number": "12510", "name": "Guwahati - SMVT Bengaluru SF Express", "source": "GHY", "destination": "SMVB", "zone": "NFR", "distance_km": 2990, "type": "Superfast"},
    "12957": {"number": "12957", "name": "Swarna Jayanti Rajdhani", "source": "ADI", "destination": "NDLS", "zone": "WR", "distance_km": 934, "type": "Rajdhani"},
    "12423": {"number": "12423", "name": "Dibrugarh Rajdhani Express", "source": "GHY", "destination": "NDLS", "zone": "NFR", "distance_km": 1880, "type": "Rajdhani"},
    "22436": {"number": "22436", "name": "Vande Bharat Express", "source": "NDLS", "destination": "BSB", "zone": "NR", "distance_km": 759, "type": "Vande Bharat"},
    "12124": {"number": "12124", "name": "Deccan Queen Express", "source": "PUNE", "destination": "CSMT", "zone": "CR", "distance_km": 192, "type": "Superfast"},
    "20503": {"number": "20503", "name": "Dibrugarh - New Delhi Rajdhani", "source": "DBRG", "destination": "NDLS", "zone": "NFR", "distance_km": 2430, "type": "Rajdhani"},
    "12792": {"number": "12792", "name": "Danapur - Secunderabad SF Express", "source": "DNR", "destination": "SC", "zone": "ECR", "distance_km": 1820, "type": "Superfast"},
    "12431": {"number": "12431", "name": "Trivandrum Rajdhani Express", "source": "NZM", "destination": "ERS", "zone": "NR", "distance_km": 2848, "type": "Rajdhani"},
    "12556": {"number": "12556", "name": "Gorakhdham Express", "source": "GKP", "destination": "NDLS", "zone": "NER", "distance_km": 750, "type": "Superfast"},
    "12417": {"number": "12417", "name": "Prayagraj Express", "source": "PRYJ", "destination": "NDLS", "zone": "NCR", "distance_km": 635, "type": "Superfast"},
    "12004": {"number": "12004", "name": "Lucknow Shatabdi Express", "source": "NDLS", "destination": "LKO", "zone": "NR", "distance_km": 512, "type": "Shatabdi"},
    "12801": {"number": "12801", "name": "Purushottam Express", "source": "PURI", "destination": "NDLS", "zone": "ECoR", "distance_km": 1867, "type": "Superfast"},
    "12013": {"number": "12013", "name": "Amritsar Shatabdi Express", "source": "NDLS", "destination": "ASR", "zone": "NR", "distance_km": 448, "type": "Shatabdi"},
    "12425": {"number": "12425", "name": "Jammu Rajdhani Express", "source": "NDLS", "destination": "JAT", "zone": "NR", "distance_km": 577, "type": "Rajdhani"},
    "12137": {"number": "12137", "name": "Punjab Mail", "source": "CSMT", "destination": "ASR", "zone": "CR", "distance_km": 1930, "type": "Mail"}
}

# Railway Zones in India
ZONES = [
    {"code": "NR", "name": "Northern Railway", "hq": "Delhi"},
    {"code": "WR", "name": "Western Railway", "hq": "Mumbai"},
    {"code": "CR", "name": "Central Railway", "hq": "Mumbai"},
    {"code": "ER", "name": "Eastern Railway", "hq": "Kolkata"},
    {"code": "SR", "name": "Southern Railway", "hq": "Chennai"},
    {"code": "SCR", "name": "South Central Railway", "hq": "Secunderabad"},
    {"code": "SWR", "name": "South Western Railway", "hq": "Hubballi"},
    {"code": "ECR", "name": "East Central Railway", "hq": "Hajipur"},
    {"code": "ECoR", "name": "East Coast Railway", "hq": "Bhubaneswar"},
    {"code": "NWR", "name": "North Western Railway", "hq": "Jaipur"},
    {"code": "NCR", "name": "North Central Railway", "hq": "Prayagraj"},
    {"code": "NER", "name": "North Eastern Railway", "hq": "Gorakhpur"},
    {"code": "NFR", "name": "Northeast Frontier Railway", "hq": "Guwahati"},
    {"code": "SER", "name": "South Eastern Railway", "hq": "Kolkata"},
    {"code": "SECR", "name": "South East Central Railway", "hq": "Bilaspur"},
    {"code": "WCR", "name": "West Central Railway", "hq": "Jabalpur"},
    {"code": "KRCL", "name": "Konkan Railway", "hq": "Navi Mumbai"}
]

# Travel Classes
CLASSES = [
    {"code": "1A", "name": "AC First Class (1A)", "description": "Private coupes, highest luxury, limited berths", "confirmation_profile": "Very low cancellation volume. High WL rarely clears."},
    {"code": "2A", "name": "AC 2 Tier (2A)", "description": "Curtained bays, premium comfort", "confirmation_profile": "Moderate clearance, dependent on business traveler drops."},
    {"code": "3A", "name": "AC 3 Tier (3A)", "description": "Standard AC sleeper, largest capacity", "confirmation_profile": "Highest turnover, steady cancellations until charting."},
    {"code": "3E", "name": "AC 3 Economy (3E)", "description": "Budget AC 3 Tier with 3x3 layout", "confirmation_profile": "Good turnover similar to 3A, competitive pricing."},
    {"code": "CC", "name": "AC Chair Car (CC)", "description": "Air-conditioned sitting coach for day trains", "confirmation_profile": "Fast cancellations close to departure date."},
    {"code": "SL", "name": "Sleeper Class (SL)", "description": "Non-AC sleeper coach, highest demand", "confirmation_profile": "Massive waitlist volume, high clearing velocity in normal season."}
]

# Quotas
QUOTAS = [
    {"code": "GN", "name": "General Quota (GN)", "description": "Standard quota open to all passengers nationwide."},
    {"code": "TQ", "name": "Tatkal Quota (TQ)", "description": "Last-minute premium quota opened 24h before travel."},
    {"code": "SS", "name": "Senior Citizen / Lower Berth (SS)", "description": "Earmarked for senior male (60+) and female (45+) travelers."},
    {"code": "LD", "name": "Ladies Quota (LD)", "description": "Reserved exclusively for solo female travelers and kids."},
    {"code": "PT", "name": "Physically Handicapped / Divyangjan (PT)", "description": "Specially configured berths for travelers with disabilities."}
]

# Waitlist Types and Clearance Priority
WAITLIST_TYPES = [
    {
        "code": "GNWL",
        "name": "General Waitlist",
        "priority": "Highest (Priority 1)",
        "clearance_rate": "87.0%",
        "description": "Issued when originating from or near the starting terminal. First to receive seats vacated anywhere on the train."
    },
    {
        "code": "RLWL",
        "name": "Remote Location Waitlist",
        "priority": "High (Priority 2)",
        "clearance_rate": "72.1%",
        "description": "Issued for intermediate major stations with designated local quota. Confirms when travelers within that block cancel."
    },
    {
        "code": "PQWL",
        "name": "Pooled Quota Waitlist",
        "priority": "Low (Priority 3)",
        "clearance_rate": "50.6%",
        "description": "Shared pool for intermediate short-distance stations. Low clearance probability due to tiny pooled berth quotas."
    },
    {
        "code": "RSWL",
        "name": "Roadside Waitlist",
        "priority": "Low (Priority 4)",
        "clearance_rate": "49.2%",
        "description": "Allotted for small wayside stations without originating priority. Clears only after local quota cancellations."
    },
    {
        "code": "TQWL",
        "name": "Tatkal Waitlist",
        "priority": "Lowest (Priority 5)",
        "clearance_rate": "36.8%",
        "description": "Tatkal waitlist tickets almost NEVER confirm because Tatkal tickets incur 100% loss upon cancellation, hence few cancellations occur."
    }
]

# Major Indian Festivals & Travel Rush Periods
FESTIVAL_CALENDAR = [
    {"name": "Pongal / Makar Sankranti / Magh Bihu", "month": 1, "days": [12, 13, 14, 15, 16, 17, 18]},
    {"name": "Republic Day Long Weekend", "month": 1, "days": [24, 25, 26, 27]},
    {"name": "Holi Rush", "month": 3, "days": [3, 4, 5, 6, 7, 8, 20, 21, 22, 23, 24, 25]},
    {"name": "Eid-ul-Fitr / Ugadi / Gudi Padwa", "month": 3, "days": [17, 18, 19, 20, 21, 22, 30, 31]},
    {"name": "Bohag Bihu / Vishu / Tamil New Year", "month": 4, "days": [12, 13, 14, 15, 16]},
    {"name": "Summer Vacation Peak", "month": 5, "days": list(range(1, 32))},
    {"name": "Summer Vacation Peak (June)", "month": 6, "days": list(range(1, 16))},
    {"name": "Independence Day Long Weekend", "month": 8, "days": [13, 14, 15, 16, 17]},
    {"name": "Raksha Bandhan / Onam", "month": 8, "days": [26, 27, 28, 29, 30, 31]},
    {"name": "Ganesh Chaturthi", "month": 9, "days": [14, 15, 16, 17, 18, 19, 20]},
    {"name": "Durga Puja / Navratri / Dussehra", "month": 10, "days": [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]},
    {"name": "Diwali / Kali Puja", "month": 11, "days": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]},
    {"name": "Chhath Puja", "month": 11, "days": [13, 14, 15, 16, 17, 18, 19, 20]},
    {"name": "Christmas / New Year Rush", "month": 12, "days": list(range(20, 32))}
]

def detect_festival(date_obj) -> tuple[int, str]:
    """Check if date falls within major Indian travel rush."""
    month = date_obj.month
    day = date_obj.day
    for fest in FESTIVAL_CALENDAR:
        if fest["month"] == month and day in fest["days"]:
            return 1, fest["name"]
    return 0, "Regular Season"
