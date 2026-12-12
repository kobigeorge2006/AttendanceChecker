from Application.DataBase import Database
from Application import AttendanceService
from Application.QrCodeGenerator import QRCodeGenerator

database = Database()
service = AttendanceService(database)

# Create a class and start a session
roster = service.create_class("Test Class")
session = service.start_session(roster.class_id)

# Generate and display its QR code
generator = QRCodeGenerator()
url = session.get_check_in_url()
image = generator.generate_code(url)

image.show()