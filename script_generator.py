"""
Script Generator - Auto-generate Selenium scripts from recorded interactions
"""

import json
from datetime import datetime
from pathlib import Path


class ScriptGenerator:
    """Generate Selenium automation scripts from recorded interactions"""

    def __init__(self, interaction_log_path):
        self.log_path = Path(interaction_log_path)
        self.interactions = self._load_interactions()
        self.filtered_interactions = self._filter_noise()

    def _load_interactions(self):
        """Load interactions from JSON log (handles pretty-printed JSON objects)"""
        with open(self.log_path, 'r', encoding='utf-8') as f:
            content = f.read()

            # Split on }\n{ pattern to separate individual JSON objects
            json_objects = []
            parts = content.split('}\n{')

            for i, part in enumerate(parts):
                # Add back the braces that were removed by split
                if i == 0:
                    json_str = part + '}'
                elif i == len(parts) - 1:
                    json_str = '{' + part
                else:
                    json_str = '{' + part + '}'

                try:
                    json_objects.append(json.loads(json_str))
                except json.JSONDecodeError as e:
                    print(f"[WARNING] Skipping invalid JSON object: {e}")
                    continue

            return json_objects

    def _filter_noise(self):
        """Filter out noise: duplicate hovers, rapid duplicate clicks"""
        filtered = []
        last_hover = None
        last_click = None
        last_click_time = None

        for interaction in self.interactions:
            event_type = interaction.get('event_type')

            # Skip all hover events (too noisy)
            if event_type == 'hover':
                continue

            # Skip duplicate clicks on same element within 1 second
            if event_type == 'click':
                element = interaction.get('element', {})
                selectors = element.get('selectors', {})
                timestamp_str = interaction.get('timestamp', '')

                # Parse timestamp
                try:
                    timestamp = datetime.fromisoformat(timestamp_str)
                except:
                    timestamp = datetime.now()

                click_selector = selectors.get('css_selector') or selectors.get('xpath_absolute')

                # Check if duplicate
                if last_click == click_selector and last_click_time:
                    time_diff = (timestamp - last_click_time).total_seconds()
                    if time_diff < 1.0:
                        continue  # Skip duplicate click

                last_click = click_selector
                last_click_time = timestamp

            filtered.append(interaction)

        return filtered

    def generate_script(self, output_path=None):
        """Generate complete Selenium script"""
        script_lines = []

        # Header
        script_lines.extend(self._generate_header())

        # Main function
        script_lines.append("\ndef main():")
        script_lines.append("    \"\"\"Auto-generated from recorded session\"\"\"")
        script_lines.append("    driver = setup_driver()")
        script_lines.append("    wait = WebDriverWait(driver, 20)")
        script_lines.append("")
        script_lines.append("    try:")

        # Process interactions
        for i, interaction in enumerate(self.filtered_interactions):
            lines = self._generate_interaction_code(interaction, i)
            script_lines.extend([f"        {line}" for line in lines])
            script_lines.append("")

        # Footer
        script_lines.extend(self._generate_footer())

        script_content = '\n'.join(script_lines)

        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            print(f"[INFO] Generated script: {output_path}")

        return script_content

    def _generate_header(self):
        """Generate script header with imports"""
        # Convert Windows backslashes to forward slashes to avoid escape sequence issues
        source_path = str(self.log_path).replace('\\', '/')
        return [
            '"""',
            'Auto-generated Selenium script',
            f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            f'Source: {source_path}',
            '"""',
            '',
            'import time',
            'import os',
            'from pathlib import Path',
            'from selenium import webdriver',
            'from selenium.webdriver.common.by import By',
            'from selenium.webdriver.support.ui import WebDriverWait, Select',
            'from selenium.webdriver.support import expected_conditions as EC',
            'import undetected_chromedriver as uc',
            '',
            '',
            'def setup_driver():',
            '    """Initialize WebDriver"""',
            '    driver = uc.Chrome()',
            '    driver.implicitly_wait(10)',
            '    return driver',
            '',
            '',
            'def wait_for_download_completion(download_dir, initial_files, timeout=120):',
            '    """Wait for a new file to appear and finish downloading"""',
            '    start_time = time.time()',
            '    while time.time() - start_time < timeout:',
            '        current_files = set(os.listdir(download_dir))',
            '        new_files = current_files - initial_files',
            '        ',
            '        # Remove temporary/partial downloads',
            '        complete_files = {f for f in new_files if not f.endswith((".crdownload", ".tmp", ".part"))}',
            '        ',
            '        if complete_files:',
            '            new_file = list(complete_files)[0]',
            '            file_path = os.path.join(download_dir, new_file)',
            '            ',
            '            # Check file size stability (ensure download is complete)',
            '            time.sleep(1)',
            '            size1 = os.path.getsize(file_path)',
            '            time.sleep(2)',
            '            size2 = os.path.getsize(file_path)',
            '            ',
            '            if size1 == size2 and size2 > 0:',
            '                print(f"Download complete: {new_file}")',
            '                return file_path',
            '        ',
            '        time.sleep(1)',
            '    ',
            '    raise TimeoutError(f"Download did not complete within {timeout} seconds")',
            '',
        ]

    def _generate_interaction_code(self, interaction, index):
        """Generate code for a single interaction"""
        event_type = interaction.get('event_type')
        lines = []

        if event_type == 'page_load':
            url = interaction.get('url')
            lines.append(f"# Step {index + 1}: Navigate to page")
            lines.append(f'print("Navigating to {url}...")')
            lines.append(f'driver.get("{url}")')
            lines.append('time.sleep(2)  # Wait for page to load')

        elif event_type == 'click':
            element = interaction.get('element', {})
            selectors = element.get('selectors', {})
            context = element.get('context', {})
            attributes = element.get('attributes', {})
            element_text = element.get('text', '')[:50]

            # Check if this is likely a download button
            is_download = False
            download_keywords = ['download', 'scarica', 'télécharger', 'descargar', '다운로드']
            if element_text and any(keyword in element_text.lower() for keyword in download_keywords):
                is_download = True
            else:
                href = attributes.get('href') if attributes else None
                if href and isinstance(href, str) and href.endswith(('.zip', '.xlsx', '.xls', '.csv', '.pdf', '.doc', '.docx')):
                    is_download = True

            # KMFK Strategy: Prioritize best_selector (ARIA/role-based)
            best_selector = selectors.get('best_selector')
            element_id = selectors.get('id')
            css_selector = selectors.get('css_selector')
            xpath_relative = selectors.get('xpath_relative')
            xpath = selectors.get('xpath_absolute')
            link_text = selectors.get('link_text')
            aria_label = selectors.get('aria_label')
            role = selectors.get('role')

            lines.append(f"# Step {index + 1}: Click element")
            lines.append(f'print("Clicking: {element_text}...")')

            # Choose best selector strategy - KMFK priority: best_selector > aria > id > css > xpath
            if best_selector:
                # KMFK best_selector (can be XPath or CSS)
                if best_selector.startswith('//'):
                    lines.append(f'# Using KMFK best_selector (XPath)')
                    lines.append(f'element = wait.until(EC.element_to_be_clickable((By.XPATH, "{best_selector}")))')
                else:
                    lines.append(f'# Using KMFK best_selector (CSS)')
                    lines.append(f'element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "{best_selector}")))')
            elif aria_label:
                lines.append(f'# Using ARIA label')
                lines.append(f'element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[aria-label=\'{aria_label}\']")))')
            elif element_id:
                lines.append(f'element = wait.until(EC.element_to_be_clickable((By.ID, "{element_id}")))')
            elif link_text:
                lines.append(f'element = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "{link_text}")))')
            elif xpath_relative:
                lines.append(f'element = wait.until(EC.element_to_be_clickable((By.XPATH, "{xpath_relative}")))')
            elif css_selector:
                lines.append(f'element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "{css_selector}")))')
            elif xpath:
                lines.append(f'element = wait.until(EC.element_to_be_clickable((By.XPATH, "{xpath}")))')
            else:
                lines.append('# WARNING: No reliable selector found')
                lines.append(f'# Original element: {element.get("tag_name")}')

            lines.append('element.click()')

            # If this is a download button, add download wait logic
            if is_download:
                lines.append('')
                lines.append('# Wait for download to complete')
                lines.append('download_dir = os.path.join(os.getcwd(), "downloads")')
                lines.append('os.makedirs(download_dir, exist_ok=True)')
                lines.append('initial_files = set(os.listdir(download_dir))')
                lines.append('downloaded_file = wait_for_download_completion(download_dir, initial_files)')
                lines.append('print(f"File downloaded: {downloaded_file}")')
            else:
                # Add wait time based on next interaction
                lines.append('time.sleep(2)  # Wait for action to complete')

        elif event_type == 'input':
            target = interaction.get('target', {})
            payload = interaction.get('payload', {})
            selectors = target.get('selectors', {})
            attributes = target.get('attributes', {})

            # Get value from payload
            value = payload.get('value', '')
            input_type = attributes.get('type', 'text')

            # Get best selector from nested selectors object
            element_id = selectors.get('id')
            name = selectors.get('name')
            best_selector = selectors.get('best_selector')
            css_selector = selectors.get('css_selector')

            lines.append(f"# Step {index + 1}: Input text into {input_type} field")
            lines.append(f'print("Entering text: {value[:30]}...")')

            # Choose selector - prefer KMFK best_selector strategy
            if best_selector:
                if best_selector.startswith('//'):
                    lines.append(f'element = wait.until(EC.presence_of_element_located((By.XPATH, "{best_selector}")))')
                else:
                    lines.append(f'element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "{best_selector}")))')
            elif element_id:
                lines.append(f'element = wait.until(EC.presence_of_element_located((By.ID, "{element_id}")))')
            elif name:
                lines.append(f'element = wait.until(EC.presence_of_element_located((By.NAME, "{name}")))')
            elif css_selector:
                lines.append(f'element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "{css_selector}")))')
            else:
                lines.append('# WARNING: No reliable selector for input field')

            lines.append('element.clear()')
            lines.append(f'element.send_keys("{value}")')
            lines.append('time.sleep(1)  # Wait for input to register')

        elif event_type == 'select':
            target = interaction.get('target', {})
            payload = interaction.get('payload', {})
            selectors = target.get('selectors', {})

            # Get dropdown info from nested selectors
            element_id = selectors.get('id')
            name = selectors.get('name')
            best_selector = selectors.get('best_selector')
            css_selector = selectors.get('css_selector')

            # Get selected option info
            selected_text = payload.get('selectedText', '')
            selected_value = payload.get('selectedValue', '')
            selected_index = payload.get('selectedIndex', 0)

            lines.append(f"# Step {index + 1}: Select dropdown option")
            lines.append(f'print("Selecting: {selected_text}...")')

            # Find dropdown element - prefer KMFK best_selector strategy
            if best_selector:
                if best_selector.startswith('//'):
                    lines.append(f'dropdown = wait.until(EC.presence_of_element_located((By.XPATH, "{best_selector}")))')
                else:
                    lines.append(f'dropdown = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "{best_selector}")))')
            elif element_id:
                lines.append(f'dropdown = wait.until(EC.presence_of_element_located((By.ID, "{element_id}")))')
            elif name:
                lines.append(f'dropdown = wait.until(EC.presence_of_element_located((By.NAME, "{name}")))')
            elif css_selector:
                lines.append(f'dropdown = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "{css_selector}")))')
            else:
                lines.append('# WARNING: No reliable selector for dropdown')

            lines.append('select = Select(dropdown)')

            # Choose best selection method
            if selected_text and selected_text != selected_value:
                # Use visible text (best for non-English text like Korean)
                lines.append(f'select.select_by_visible_text("{selected_text}")')
            elif selected_value:
                lines.append(f'select.select_by_value("{selected_value}")')
            else:
                lines.append(f'select.select_by_index({selected_index})')

            lines.append('time.sleep(1)  # Wait for dropdown selection to register')

        elif event_type == 'custom_dropdown_select':
            target = interaction.get('target', {})
            payload = interaction.get('payload', {})

            # Get dropdown button info
            element_id = target.get('id')
            best_selector = target.get('bestSelector')
            role = target.get('role', 'combobox')

            # Get selected option info
            selected_text = payload.get('selectedOptionText', '')
            selected_selector = payload.get('selectedOptionSelector', '')
            available_options = payload.get('availableOptions', [])

            lines.append(f"# Step {index + 1}: Select custom dropdown option (role='{role}')")
            lines.append(f'print("Selecting custom dropdown: {selected_text}...")')

            # Find and click the dropdown button
            if element_id:
                lines.append(f'dropdown_button = wait.until(EC.element_to_be_clickable((By.ID, "{element_id}")))')
            elif best_selector:
                lines.append(f'dropdown_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "{best_selector}")))')
            else:
                lines.append('# WARNING: No reliable selector for custom dropdown button')
                lines.append('# You may need to manually specify the selector')

            # Scroll into view and click to open dropdown
            lines.append('driver.execute_script("arguments[0].scrollIntoView({behavior: \'instant\', block: \'center\'});", dropdown_button)')
            lines.append('time.sleep(0.5)')
            lines.append('dropdown_button.click()')
            lines.append('time.sleep(1)  # Wait for dropdown to open')

            # Find and click the option
            if selected_text:
                # Try to find by exact text match in listbox
                lines.append(f'# Find option with text: {selected_text}')
                lines.append(f'option = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@role=\'listbox\']//div[@role=\'option\' and contains(., \'{selected_text}\')]")))')
                lines.append('option.click()')
            elif selected_selector:
                lines.append(f'option = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "{selected_selector}")))')
                lines.append('option.click()')
            else:
                lines.append('# WARNING: No reliable selector for option')

            lines.append('time.sleep(1)  # Wait for selection to register')

        elif event_type == 'iframe_switch':
            payload = interaction.get('payload', {})
            path = payload.get('path', [])
            switch_to_default = payload.get('switchToDefault', False)

            lines.append(f"# Step {index + 1}: Switch iframe context")

            if switch_to_default:
                lines.append('print("Switching to default content...")')
                lines.append('driver.switch_to.default_content()')
            else:
                lines.append('print("Switching iframe context...")')
                lines.append('driver.switch_to.default_content()')

                for frame_info in path:
                    frame_type = frame_info.get('type')
                    frame_value = frame_info.get('value')

                    if frame_type == 'name':
                        lines.append(f'driver.switch_to.frame("{frame_value}")')
                    elif frame_type == 'id':
                        lines.append(f'iframe = driver.find_element(By.ID, "{frame_value}")')
                        lines.append('driver.switch_to.frame(iframe)')
                    elif frame_type == 'index':
                        lines.append(f'driver.switch_to.frame({frame_value})')

            lines.append('time.sleep(0.5)')

        elif event_type == 'navigate':
            url = interaction.get('url')
            lines.append(f"# Step {index + 1}: Page navigation detected")
            lines.append(f'# URL changed to: {url}')
            lines.append('time.sleep(2)  # Wait for navigation')

        elif event_type == 'scroll':
            scroll_data = interaction.get('additional_data', {}).get('scroll_position', {})
            scroll_y = scroll_data.get('scrollY', 0)
            lines.append(f"# Step {index + 1}: Scroll page")
            lines.append(f'driver.execute_script("window.scrollTo(0, {scroll_y})")')

        return lines

    def _generate_footer(self):
        """Generate script footer"""
        return [
            '',
            '        print("Script completed successfully!")',
            '',
            '    except Exception as e:',
            '        print(f"Error: {e}")',
            '        import traceback',
            '        traceback.print_exc()',
            '',
            '    finally:',
            '        print("Closing browser...")',
            '        driver.quit()',
            '',
            '',
            'if __name__ == "__main__":',
            '    main()',
            ''
        ]

    def generate_summary(self):
        """Generate a summary of the recorded session"""
        summary = {
            'total_interactions': len(self.interactions),
            'filtered_interactions': len(self.filtered_interactions),
            'clicks': sum(1 for i in self.filtered_interactions if i.get('event_type') == 'click'),
            'inputs': sum(1 for i in self.filtered_interactions if i.get('event_type') == 'input'),
            'selects': sum(1 for i in self.filtered_interactions if i.get('event_type') == 'select'),
            'custom_dropdown_selects': sum(1 for i in self.filtered_interactions if i.get('event_type') == 'custom_dropdown_select'),
            'navigations': sum(1 for i in self.filtered_interactions if i.get('event_type') == 'navigate'),
            'page_loads': sum(1 for i in self.filtered_interactions if i.get('event_type') == 'page_load'),
        }
        return summary


def main():
    """CLI entry point for script generator"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python script_generator.py <interaction_log.json> [output_script.py]")
        sys.exit(1)

    log_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else 'generated_script.py'

    print(f"\nGenerating script from: {log_path}")

    generator = ScriptGenerator(log_path)
    summary = generator.generate_summary()

    print("\n" + "="*70)
    print("SESSION SUMMARY")
    print("="*70)
    print(f"Total interactions recorded: {summary['total_interactions']}")
    print(f"After noise filtering: {summary['filtered_interactions']}")
    print(f"  - Clicks: {summary['clicks']}")
    print(f"  - Inputs: {summary['inputs']}")
    print(f"  - Selects (dropdowns): {summary['selects']}")
    print(f"  - Navigations: {summary['navigations']}")
    print(f"  - Page loads: {summary['page_loads']}")
    print("="*70)

    generator.generate_script(output_path)

    print(f"\n[OK] Script generated successfully: {output_path}")
    print("\nTo run the generated script:")
    print(f"  python {output_path}")


if __name__ == "__main__":
    main()
