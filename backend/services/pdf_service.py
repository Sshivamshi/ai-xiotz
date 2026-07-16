"""Selenium CDP PDF generation (simplified branded wrapper)."""
from __future__ import annotations

import base64
import os
import tempfile
from typing import Any

import markdown as md

from backend.config_bridge import BrandManager
from backend.paths import PROJECT_ROOT
from utils.output_manager import OutputManager


def _b64(path: str | None) -> str | None:
    if not path or not os.path.exists(path):
        return None
    with open(path, "rb") as handle:
        return base64.b64encode(handle.read()).decode()


def generate_pdf_from_markdown(
    markdown_content: str,
    customer_name: str,
    brand: str = "xiotz",
    title: str = "Cyber Intelligence Report",
    report_type: str = "IntelligenceReport",
) -> dict[str, Any]:
    brand_manager = BrandManager(brand)
    colors = brand_manager.get_colors()
    primary = colors.get("primary", "#0B3954")

    def safe_asset(getter):
        try:
            return _b64(getter())
        except Exception:
            return None

    logo_b64 = safe_asset(brand_manager.get_pdf_logo) or safe_asset(brand_manager.get_login_logo)
    body_html = md.markdown(markdown_content or "", extensions=["tables", "fenced_code"])
    logo_img = (
        f'<img src="data:image/png;base64,{logo_b64}" style="height:48px;" />' if logo_b64 else ""
    )
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>
  body {{ font-family: Georgia, 'Times New Roman', serif; color: #0f172a; margin: 40px; }}
  h1,h2,h3 {{ color: {primary}; }}
  table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 12px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }}
  th {{ background: #e2e8f0; }}
  .header {{ display:flex; justify-content:space-between; align-items:center; margin-bottom: 24px; border-bottom: 2px solid {primary}; padding-bottom: 12px; }}
</style></head>
<body>
  <div class="header"><div>{logo_img}</div><div><strong>{title}</strong><br>{customer_name}</div></div>
  {body_html}
</body></html>"""

    chrome_tmp = PROJECT_ROOT / "src" / ".tmp_chrome"
    chrome_tmp.mkdir(parents=True, exist_ok=True)
    profile_dir = tempfile.mkdtemp(prefix="chrome_profile_", dir=str(chrome_tmp))
    html_path = os.path.join(profile_dir, "report.html")
    with open(html_path, "w", encoding="utf-8") as handle:
        handle.write(html)

    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
    except ImportError as exc:
        raise RuntimeError("Selenium / webdriver-manager are required for PDF generation.") from exc

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--user-data-dir={profile_dir}")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    try:
        driver.get(f"file://{html_path}")
        pdf = driver.execute_cdp_cmd(
            "Page.printToPDF",
            {"printBackground": True, "landscape": False, "paperWidth": 8.27, "paperHeight": 11.69},
        )
        pdf_bytes = base64.b64decode(pdf["data"])
    finally:
        driver.quit()

    path = OutputManager().save_file(
        file_bytes=pdf_bytes,
        customer_name=customer_name,
        report_type=report_type,
        extension="pdf",
    )
    return {"path": path, "filename": os.path.basename(path)}
