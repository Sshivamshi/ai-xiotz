import os
from datetime import datetime
import re


class OutputManager:
    def __init__(self):
        self.base_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "..",
            "output"
        )
        self.base_dir = os.path.abspath(self.base_dir)
        os.makedirs(self.base_dir, exist_ok=True)

    def _sanitize(self, text):
        text = re.sub(r"[^A-Za-z0-9]", "", text)
        return text or "UnknownCustomer"

    def _timestamp(self):
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def _get_customer_folder(self, customer_name):
        clean_name = self._sanitize(customer_name)
        customer_path = os.path.join(self.base_dir, clean_name)
        os.makedirs(customer_path, exist_ok=True)
        return customer_path

    def build_filename(self, customer_name, report_type, extension):
        clean_customer = self._sanitize(customer_name)
        clean_type = self._sanitize(report_type)
        timestamp = self._timestamp()

        filename = f"{clean_customer}_{clean_type}_{timestamp}.{extension}"
        folder = self._get_customer_folder(customer_name)

        return os.path.join(folder, filename)

    def save_file(self, file_bytes, customer_name, report_type, extension):
        path = self.build_filename(customer_name, report_type, extension)

        with open(path, "wb") as f:
            f.write(file_bytes)

        return path
