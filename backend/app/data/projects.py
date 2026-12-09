PROJECTS = [
    {
        "id": "mymoney",
        "name": "MyMoney",
        "category": "Software Development",
        "description": (
            "MyMoney is a personal finance application with a local preview and a "
            "modular FastAPI application. It includes finance and account workflows, "
            "with PostgreSQL-backed multi-user architecture kept separate from the "
            "legacy SQLite preview."
        ),
        "technologies": [
            "Python",
            "FastAPI",
            "HTML",
            "CSS",
            "JavaScript",
            "SQLite",
            "PostgreSQL",
            "SQLAlchemy",
        ],
        "features": [
            "Income, spending, budgets, savings, loans, and person-wise ledger tracking",
            "FastAPI account pages and finance APIs",
            "Separate modular multi-user backend with user sessions",
        ],
        "github_url": "https://github.com/sturdyiestuti/Mymoney",
        "image": None,
        "image_alt": None,
    },
    {
        "id": "console-based-chat-system",
        "name": "Console-Based Chat System",
        "category": "Software Development",
        "description": (
            "A C++ console application implementing a foundational registration "
            "and login module. It currently provides a menu, registration, "
            "duplicate-username checks, and file-based account storage."
        ),
        "technologies": ["C++", "iostream", "fstream", "File Storage"],
        "features": [
            "Console menu and numbered input",
            "Duplicate-username validation",
            "Account records stored in users.txt",
            "Registration limit of 10 users",
        ],
        "github_url": "https://github.com/sturdyiestuti/Console-Based-Chat-System-",
        "image": None,
        "image_alt": None,
    },
    {
        "id": "flight-radar-simulation",
        "name": "Flight Radar Simulation",
        "category": "Academic & Technical Projects",
        "description": (
            "A C++ console simulation that models aircraft activity on a virtual "
            "radar screen using object-oriented classes and rule-based movement."
        ),
        "technologies": ["C++", "Object-Oriented Programming", "STL"],
        "features": [
            "Object-oriented flight hierarchy",
            "Virtual aircraft movement and radar status",
            "Passenger and cargo flight classes",
        ],
        "github_url": "https://github.com/sturdyiestuti/Flight-radar-simulation",
        "image": None,
        "image_alt": None,
    },
    {
        "id": "computer-graphics",
        "name": "Computer Graphics",
        "category": "Academic & Technical Projects",
        "description": (
            "A Python project exploring fundamental scan-conversion algorithms "
            "for lines, circles, and ellipses, with several implementations using Pygame."
        ),
        "technologies": ["Python", "Pygame"],
        "features": [
            "DDA line drawing",
            "Bresenham line drawing",
            "Midpoint circle drawing",
            "Midpoint ellipse drawing",
        ],
        "github_url": "https://github.com/sturdyiestuti/Computer-Graphics-",
        "image": None,
        "image_alt": None,
    },
    {
        "id": "heart-rate-monitoring-system",
        "name": "Heart Rate Monitoring System",
        "category": "Academic & Technical Projects",
        "description": (
            "An Arduino pulse-monitoring project that reads analog sensor data, "
            "calculates beats per minute, and presents readings through an LCD and serial output."
        ),
        "technologies": ["Arduino", "C/C++", "LiquidCrystal_I2C"],
        "features": [
            "Analog pulse sensor sampling",
            "Timer-based signal processing",
            "BPM calculation and serial output",
            "I2C LCD display",
        ],
        "github_url": "https://github.com/sturdyiestuti/Heart-rate-monitoring-system",
        "image": "/images/heart-rate-circuit.png",
        "image_alt": "Circuit diagram for the Arduino heart rate monitoring system.",
    },
]
