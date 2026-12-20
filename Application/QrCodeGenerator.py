import qrcode

class QrCodeGenerator:
    def generate_qr_code(self, check_in_url: str):
        qr_image = qrcode.make(check_in_url)
        return qr_image.get_image()