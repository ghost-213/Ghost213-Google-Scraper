#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╭────────────────────────────────────────────────────────────╮
│  Google Dork Domain Scraper v1.0.0                         │
│  Coded By Ghost 213                                        │
│  Features: CAPTCHA Detection, Auto-Browser, Multi-Platform │
╰────────────────────────────────────────────────────────────╯
"""

import time
import re
import os
import sys
from urllib.parse import urlparse, parse_qs
from collections import OrderedDict

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.firefox.options import Options as FirefoxOptions
    from selenium.webdriver.firefox.service import Service as FirefoxService
    from selenium.common.exceptions import (
        TimeoutException, 
        NoSuchElementException, 
        WebDriverException,
        ElementNotInteractableException
    )
except ImportError:
    print("[!] Selenium not installed. Installing...")
    os.system(f"{sys.executable} -m pip install selenium")
    print("[+] Please restart the script")
    sys.exit(0)

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except ImportError:
    print("[!] Colorama not installed. Installing...")
    os.system(f"{sys.executable} -m pip install colorama")
    print("[+] Please restart the script")
    sys.exit(0)

# Initialize colorama
init(autoreset=True)

class GhostDorkScraper:
    def __init__(self):
        self.driver = None
        self.domains = OrderedDict()
        self.captcha_detected = False
        self.current_page = 1
        self.dork = ""
        self.max_pages = 0
        self.output_file = ""
        self.base_url = "https://www.google.com"
        
    def banner(self):
        """Display Ghost 213 Banner"""
        print(f"""{Fore.CYAN}


  ____ _               _     ____  _ _____ 
 / ___| |__   ___  ___| |_  |___ \/ |___ / 
| |  _| '_ \ / _ \/ __| __|   __) | | |_ \ 
| |_| | | | | (_) \__ \ |_   / __/| |___) |
 \____|_| |_|\___/|___/\__| |_____|_|____/ 

 
        {Fore.RED}Google Dork Domain Scraper | Coded By Ghost 213{Style.RESET_ALL}
        {Fore.YELLOW}[!] For Educational & Authorized Testing Only{Style.RESET_ALL}
        """)

    def setup_driver(self):
        """Initialize Firefox WebDriver with stealth settings"""
        print(f"{Fore.YELLOW}[*] Initializing Firefox WebDriver...{Style.RESET_ALL}")
        
        try:
            options = FirefoxOptions()
            
            # Stealth options to avoid detection
            options.add_argument("--width=1366")
            options.add_argument("--height=768")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.set_preference("dom.webdriver.enabled", False)
            options.set_preference('useAutomationExtension', False)
            options.set_preference("general.useragent.override", 
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0")
            
            # Headless mode disabled to see CAPTCHA
            # options.add_argument("--headless")  
            
            # Disable automation flags
            options.set_preference("dom.webnotifications.enabled", False)
            options.set_preference("intl.accept_languages", "en-US,en")
            options.set_preference("browser.download.start_downloads_in_tmp_dir", True)
            
            # Try to find geckodriver
            driver_paths = [
                "geckodriver",  # In PATH
                "/usr/local/bin/geckodriver",  # Linux/Mac
                "/usr/bin/geckodriver",  # Linux
                "C:\\Program Files\\Mozilla Firefox\\geckodriver.exe",  # Windows
                "C:\\Users\\{}\\AppData\\Local\\Mozilla Firefox\\geckodriver.exe".format(os.getenv('USERNAME')),
                "./geckodriver.exe",  # Current directory Windows
                "./geckodriver"  # Current directory Linux
            ]
            
            driver = None
            for path in driver_paths:
                try:
                    if path == "geckodriver":
                        driver = webdriver.Firefox(options=options)
                    else:
                        if os.path.exists(path):
                            service = FirefoxService(executable_path=path)
                            driver = webdriver.Firefox(service=service, options=options)
                    if driver:
                        break
                except Exception as e:
                    continue
            
            if not driver:
                print(f"{Fore.RED}[!] Firefox WebDriver not found!{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[*] Please install geckodriver:{Style.RESET_ALL}")
                print("    Linux: sudo apt install firefox-geckodriver")
                print("    Or download from: https://github.com/mozilla/geckodriver/releases")
                sys.exit(1)
            
            # Remove webdriver property to avoid detection
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.driver = driver
            print(f"{Fore.GREEN}[+] Firefox WebDriver initialized successfully{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] Error initializing WebDriver: {str(e)}{Style.RESET_ALL}")
            return False

    def check_captcha(self):
        """
        Detect various types of CAPTCHA/reCAPTCHA
        Returns True if CAPTCHA detected, False otherwise
        """
        try:
            # Check for reCAPTCHA iframe
            recaptcha_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                "iframe[src*='recaptcha'], iframe[src*='google.com/recaptcha']")
            
            # Check for CAPTCHA text indicators
            captcha_indicators = [
                "recaptcha",
                "captcha", 
                "i'm not a robot",
                "unusual traffic",
                "automated queries",
                "suspicious activity",
                "verify you are human",
                "type the characters",
                "enter the letters"
            ]
            
            page_source = self.driver.page_source.lower()
            page_title = self.driver.title.lower()
            
            # Check URL for captcha parameters
            current_url = self.driver.current_url.lower()
            
            # Multiple detection methods
            captcha_detected = False
            
            # Method 1: reCAPTCHA iframe
            if len(recaptcha_elements) > 0:
                captcha_detected = True
                
            # Method 2: Text indicators in page source
            for indicator in captcha_indicators:
                if indicator in page_source or indicator in page_title:
                    captcha_detected = True
                    break
            
            # Method 3: URL patterns
            if "captcha" in current_url or "sorry" in current_url:
                captcha_detected = True
                
            # Method 4: Check for specific divs (Google's CAPTCHA container)
            try:
                captcha_div = self.driver.find_element(By.ID, "captcha")
                if captcha_div.is_displayed():
                    captcha_detected = True
            except:
                pass
            
            # Method 5: Check for text input with "captcha" in name/id
            try:
                inputs = self.driver.find_elements(By.TAG_NAME, "input")
                for inp in inputs:
                    name = (inp.get_attribute("name") or "").lower()
                    id_attr = (inp.get_attribute("id") or "").lower()
                    if "captcha" in name or "captcha" in id_attr:
                        captcha_detected = True
                        break
            except:
                pass
                
            return captcha_detected
            
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Error during CAPTCHA check: {str(e)}{Style.RESET_ALL}")
            return False

    def handle_captcha(self):
        """Handle CAPTCHA detection and manual verification"""
        print(f"\n{Fore.RED}{'='*60}")
        print(f"{Fore.RED}[!!!] CAPTCHA DETECTED [!!!]")
        print(f"{Fore.RED}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Browser is open. Please solve the CAPTCHA manually.")
        print(f"[*] Current URL: {self.driver.current_url}")
        print(f"[*] Page Title: {self.driver.title}")
        print(f"\n{Fore.CYAN}[+] Instructions:")
        print(f"    1. Complete the CAPTCHA in the opened Firefox window")
        print(f"    2. Return to this terminal")
        print(f"    3. Press ENTER to continue scraping...")
        print(f"{Fore.YELLOW}[*] Do NOT close the browser window!{Style.RESET_ALL}")
        
        input(f"\n{Fore.GREEN}[+] Press ENTER after solving CAPTCHA...{Style.RESET_ALL}")
        
        # Wait a moment for page to load after CAPTCHA
        time.sleep(3)
        
        # Verify CAPTCHA is solved by checking if we're back to search results
        if self.check_captcha():
            print(f"{Fore.RED}[!] CAPTCHA still detected. Please solve it completely.")
            return self.handle_captcha()
        else:
            print(f"{Fore.GREEN}[+] CAPTCHA solved! Resuming scraping...{Style.RESET_ALL}")
            return True

    def extract_domains(self):
        """Extract unique domains from current search results page"""
        found_domains = []
        
        try:
            # Wait for search results to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.g, div.tF2Cxc, .yuRUbf"))
            )
            
            # Multiple selectors for Google result containers (they change often)
            selectors = [
                "div.g",           # Classic result
                "div.tF2Cxc",      # Modern result
                ".yuRUbf",         # Link container
                "div[data-header-feature]",
                "div[data-result-index]"
            ]
            
            results = []
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        results.extend(elements)
                except:
                    continue
            
            # Extract links
            for result in results:
                try:
                    # Find anchor tags
                    links = result.find_elements(By.TAG_NAME, "a")
                    for link in links:
                        href = link.get_attribute("href")
                        if href and href.startswith("http"):
                            # Parse domain
                            parsed = urlparse(href)
                            domain = parsed.netloc.lower()
                            
                            # Clean domain (remove www.)
                            if domain.startswith("www."):
                                domain = domain[4:]
                                
                            # Filter out Google domains
                            if not any(x in domain for x in ["google.", "youtube.", "blogger.com"]):
                                if domain and domain not in self.domains:
                                    self.domains[domain] = True
                                    found_domains.append(domain)
                                    print(f"{Fore.GREEN}[+] Found: {domain}{Style.RESET_ALL}")
                except Exception as e:
                    continue
                    
        except TimeoutException:
            print(f"{Fore.YELLOW}[!] Timeout waiting for results{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Error extracting domains: {str(e)}{Style.RESET_ALL}")
            
        return found_domains

    def navigate_to_page(self, page_num):
        """Navigate to specific Google result page"""
        try:
            if page_num == 1:
                return True
                
            # Calculate start parameter (Google uses 0, 10, 20...)
            start = (page_num - 1) * 10
            
            # Construct URL with dork and page
            search_url = f"{self.base_url}/search?q={self.dork.replace(' ', '+')}&start={start}"
            
            print(f"\n{Fore.CYAN}[*] Navigating to page {page_num}...")
            print(f"[*] URL: {search_url}{Style.RESET_ALL}")
            
            self.driver.get(search_url)
            time.sleep(2)  # Wait for load
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] Error navigating to page {page_num}: {str(e)}{Style.RESET_ALL}")
            return False

    def check_no_results(self):
        """Check if Google shows no more results"""
        try:
            no_results_indicators = [
                "did not match any documents",
                "did not match",
                "no results found",
                "try different keywords",
                "try fewer keywords"
            ]
            
            page_text = self.driver.page_source.lower()
            
            for indicator in no_results_indicators:
                if indicator in page_text:
                    return True
                    
            # Check for end of results
            if self.driver.find_elements(By.ID, "ofr"):  # "In order to show you the most relevant results..."
                return True
                
            return False
            
        except:
            return False

    def save_results(self):
        """Save domains to output file"""
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                f.write(f"# Ghost 213 - Google Dork Scraper Results\n")
                f.write(f"# Dork: {self.dork}\n")
                f.write(f"# Total Pages Requested: {self.max_pages}\n")
                f.write(f"# Pages Successfully Scraped: {self.current_page - 1}\n")
                f.write(f"# Total Unique Domains: {len(self.domains)}\n")
                f.write(f"# Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*50 + "\n\n")
                
                for domain in self.domains.keys():
                    f.write(f"{domain}\n")
                    
            print(f"\n{Fore.GREEN}{'='*60}")
            print(f"{Fore.GREEN}[+] Results saved successfully!")
            print(f"{Fore.GREEN}[+] File: {os.path.abspath(self.output_file)}")
            print(f"{Fore.GREEN}[+] Total Unique Domains: {len(self.domains)}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}[!] Error saving results: {str(e)}{Style.RESET_ALL}")

    def run(self):
        """Main execution flow"""
        self.banner()
        
        # Get user input
        print(f"{Fore.CYAN}[?] Enter Google Dork query:{Style.RESET_ALL}")
        print(f"    Example: inurl:admin.php | intitle:index.of | ext:sql | site:target.com")
        self.dork = input(f"{Fore.YELLOW}    Dork > {Style.RESET_ALL}").strip()
        
        if not self.dork:
            print(f"{Fore.RED}[!] No dork provided. Exiting.{Style.RESET_ALL}")
            return
            
        print(f"\n{Fore.CYAN}[?] How many pages to scrape? (1-50, recommend 5-10):{Style.RESET_ALL}")
        try:
            self.max_pages = int(input(f"{Fore.YELLOW}    Pages > {Style.RESET_ALL}").strip())
            if self.max_pages < 1 or self.max_pages > 50:
                self.max_pages = 10
                print(f"{Fore.YELLOW}[*] Invalid input. Using default: 10 pages{Style.RESET_ALL}")
        except:
            self.max_pages = 10
            print(f"{Fore.YELLOW}[*] Invalid input. Using default: 10 pages{Style.RESET_ALL}")
            
        # Set output filename
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        safe_dork = re.sub(r'[^\w]', '_', self.dork[:30])
        self.output_file = f"ghost213_domains_{safe_dork}_{timestamp}.txt"
        
        print(f"\n{Fore.CYAN}[*] Configuration:")
        print(f"    Dork: {self.dork}")
        print(f"    Max Pages: {self.max_pages}")
        print(f"    Output: {self.output_file}{Style.RESET_ALL}")
        
        confirm = input(f"\n{Fore.YELLOW}[?] Press ENTER to start or CTRL+C to cancel...{Style.RESET_ALL}")
        
        # Setup driver
        if not self.setup_driver():
            return
            
        try:
            # Start scraping
            print(f"\n{Fore.CYAN}[*] Starting Google Dork scraping...{Style.RESET_ALL}")
            
            for page in range(1, self.max_pages + 1):
                self.current_page = page
                print(f"\n{Fore.CYAN}{'='*60}")
                print(f"{Fore.CYAN}[*] Scraping Page {page}/{self.max_pages}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
                
                # Navigate to page
                if not self.navigate_to_page(page):
                    print(f"{Fore.RED}[!] Failed to navigate to page {page}{Style.RESET_ALL}")
                    break
                
                # Check for CAPTCHA
                if self.check_captcha():
                    if not self.handle_captcha():
                        print(f"{Fore.RED}[!] CAPTCHA handling failed. Stopping.{Style.RESET_ALL}")
                        break
                
                # Check if no more results
                if self.check_no_results():
                    print(f"{Fore.YELLOW}[*] No more results found. Stopping.{Style.RESET_ALL}")
                    break
                
                # Extract domains
                found = self.extract_domains()
                print(f"{Fore.GREEN}[+] Found {len(found)} new domains on this page{Style.RESET_ALL}")
                
                # Delay between pages to avoid rate limiting
                if page < self.max_pages:
                    delay = 3
                    print(f"{Fore.YELLOW}[*] Waiting {delay} seconds before next page...{Style.RESET_ALL}")
                    time.sleep(delay)
            
            # Final stats
            print(f"\n{Fore.GREEN}{'='*60}")
            print(f"{Fore.GREEN}[*] Scraping Completed!")
            print(f"{Fore.GREEN}[*] Pages Processed: {self.current_page}")
            print(f"{Fore.GREEN}[*] Total Unique Domains: {len(self.domains)}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            
            # Save results
            if self.domains:
                self.save_results()
            else:
                print(f"{Fore.YELLOW}[!] No domains found to save.{Style.RESET_ALL}")
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Interrupted by user.{Style.RESET_ALL}")
            if self.domains:
                self.save_results()
        except Exception as e:
            print(f"\n{Fore.RED}[!] Error during scraping: {str(e)}{Style.RESET_ALL}")
            if self.domains:
                print(f"{Fore.YELLOW}[*] Saving partial results...{Style.RESET_ALL}")
                self.save_results()
        finally:
            # Keep browser open if CAPTCHA was detected, otherwise close
            if self.driver:
                print(f"\n{Fore.CYAN}[*] Browser will remain open for inspection.")
                print(f"[*] Close the browser window manually when done.{Style.RESET_ALL}")
                input(f"{Fore.YELLOW}[*] Press ENTER to exit script (browser stays open)...{Style.RESET_ALL}")

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import selenium
        import colorama
        return True
    except ImportError as e:
        missing = str(e).split("'")[1] if "'" in str(e) else "required packages"
        print(f"{Fore.RED}[!] Missing dependency: {missing}")
        print(f"[+] Installing required packages...{Style.RESET_ALL}")
        os.system(f"{sys.executable} -m pip install selenium colorama")
        print(f"{Fore.GREEN}[+] Dependencies installed. Please restart the script.{Style.RESET_ALL}")
        return False

if __name__ == "__main__":
    print(f"{Fore.CYAN}[*] Ghost 213 Google Dork Scraper - Initializing...{Style.RESET_ALL}")
    
    if check_dependencies():
        scraper = GhostDorkScraper()
        scraper.run()
