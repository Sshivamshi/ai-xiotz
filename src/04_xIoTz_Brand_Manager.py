import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
BRANDS_DIR = os.path.join(PROJECT_ROOT, "branding", "brands")
if not os.path.exists(BRANDS_DIR):
    BRANDS_DIR = os.path.join(BASE_DIR, "branding", "brands")


class BrandManager:
    def __init__(self, brand_name=""):
        self.available_brands = self._get_available_brands()
        self._brand_lookup = {name.lower(): name for name in self.available_brands}

        requested = (brand_name or "").strip().lower()
        default_brand = self._brand_lookup.get("xiotz") or next(iter(self.available_brands), "xIoTz")
        resolved_brand = self._brand_lookup.get(requested, default_brand)

        self.brand = resolved_brand
        self.base_path = os.path.join(BRANDS_DIR, self.brand)

    def _get_available_brands(self):
        if not os.path.exists(BRANDS_DIR):
            return ["xIoTz"]
        return [
            name for name in os.listdir(BRANDS_DIR)
            if os.path.isdir(os.path.join(BRANDS_DIR, name))
        ]

    def _asset(self, filename):
        path = os.path.join(self.base_path, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing branding asset: {path}")
        return path

    def _asset_first(self, filenames):
        for filename in filenames:
            path = os.path.join(self.base_path, filename)
            if os.path.exists(path):
                return path
        raise FileNotFoundError(
            f"Missing branding asset. Checked: {[os.path.join(self.base_path, f) for f in filenames]}"
        )

    def get_logo(self):
        return self._asset_first(["UniShield_Logo.png", "Unishield_Logo.png", "UniShield_Login_Logo.png", "xIoTz_logo.png", "logo.png"])

    def get_login_logo(self):
        return self._asset_first(["xIoTz_header_login.svg", "UniShield_Login_Logo.png", "UniShield_Logo.png", "Unishield_Logo.png", "login_logo.png", "login_logo.svg"])

    def get_pdf_logo(self):
        return self._asset_first(["UniShield_PDF_Logo.png", "UniShield_Logo.png", "Unishield_Logo.png", "UniShield_Login_Logo.png", "xIoTz_PDF_Logo.png", "pdf_logo.png"])

    def get_pdf_header(self):
        return self._asset_first(["UniShield_PDF_header.png", "UniShield_PDF_Header.png", "xIoTz_PDF_Header.png", "pdf_header.png"])

    def get_pdf_footer(self):
        return self._asset_first(["UniShield_PDF_Footer.png", "xIoTz_PDF_Footer.png", "pdf_footer.png"])

    def get_pdf_background(self):
        return self._asset_first(["UniShield_PDF_Favicon.png", "UniShield_PDF_BG.png", "xIoTz_PDF_BG.png", "pdf_background.png"])

    def get_pdf_backcover(self):
        return self._asset_first(["UniShield_PDF_Backcover.png", "xIoTz_PDF_Backcover.png", "pdf_backcover.png"])

    def get_pdf_awards(self):
        return self._asset_first(["UniShield_PDF_Awards.jpeg", "UniShield_PDF_Awards.png", "xIoTz_PDF_Awards.jpeg", "pdf_awards.png", "pdf_awards.jpeg"])

    def get_colors(self):
        with open(self._asset("colors.json"), "r") as f:
            return json.load(f)

    def get_footer_links(self):
        with open(self._asset("footer_links.json"), "r") as f:
            return json.load(f)
