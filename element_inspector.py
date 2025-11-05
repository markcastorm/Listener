"""
Element Inspector - Deep Element Analysis
Extracts comprehensive selector strategies and element metadata
"""

from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from datetime import datetime
import re


class ElementInspector:
    """Comprehensive element analysis and selector generation"""

    def __init__(self, driver, config):
        self.driver = driver
        self.config = config

    def inspect_element(self, element):
        """
        Perform deep inspection of a web element
        Returns dict with all selector strategies, attributes, and metadata
        """
        try:
            inspection_data = {
                'timestamp': datetime.now().isoformat(),
                'tag_name': element.tag_name,
                'text': element.text.strip() if element.text else '',
                'selectors': self._generate_selectors(element),
                'attributes': self._get_attributes(element),
                'css_properties': self._get_css_properties(element),
                'location': self._get_element_location(element),
                'size': self._get_element_size(element),
                'visibility': self._get_visibility_info(element),
                'context': self._get_element_context(element),
                'iframe_context': self._get_iframe_context()
            }

            # Test selector reliability if enabled
            if self.config.ADVANCED_OPTIONS.get('test_selector_reliability'):
                inspection_data['selector_reliability'] = self._test_selector_reliability(
                    inspection_data['selectors']
                )

            return inspection_data

        except StaleElementReferenceException:
            return {'error': 'Element became stale during inspection'}
        except Exception as e:
            return {'error': f'Inspection failed: {str(e)}'}

    def _generate_selectors(self, element):
        """Generate multiple selector strategies for the element"""
        selectors = {}

        try:
            # ID selector (highest priority)
            element_id = element.get_attribute('id')
            if element_id:
                selectors['id'] = element_id
                selectors['css_by_id'] = f"#{element_id}"
                selectors['xpath_by_id'] = f"//*[@id='{element_id}']"

            # Name attribute
            element_name = element.get_attribute('name')
            if element_name:
                selectors['name'] = element_name
                selectors['css_by_name'] = f"[name='{element_name}']"
                selectors['xpath_by_name'] = f"//*[@name='{element_name}']"

            # Class selector
            element_class = element.get_attribute('class')
            if element_class:
                classes = element_class.strip().split()
                selectors['classes'] = classes
                selectors['css_by_class'] = f".{'.'.join(classes)}"
                selectors['xpath_by_class'] = f"//*[@class='{element_class}']"

            # Data attributes
            data_attrs = self._get_data_attributes(element)
            if data_attrs:
                selectors['data_attributes'] = data_attrs
                for key, value in data_attrs.items():
                    selectors[f'css_by_{key}'] = f"[{key}='{value}']"

            # Link text (for <a> tags)
            if element.tag_name == 'a':
                link_text = element.text.strip()
                if link_text:
                    selectors['link_text'] = link_text
                    selectors['partial_link_text'] = link_text[:20] if len(link_text) > 20 else link_text

            # ARIA labels
            aria_label = element.get_attribute('aria-label')
            if aria_label:
                selectors['aria_label'] = aria_label
                selectors['css_by_aria'] = f"[aria-label='{aria_label}']"

            # Placeholder (for input fields)
            placeholder = element.get_attribute('placeholder')
            if placeholder:
                selectors['placeholder'] = placeholder
                selectors['css_by_placeholder'] = f"[placeholder='{placeholder}']"

            # Type attribute (for input fields)
            element_type = element.get_attribute('type')
            if element_type:
                selectors['type'] = element_type

            # Generate XPath strategies
            selectors['xpath_absolute'] = self._generate_xpath_absolute(element)
            selectors['xpath_relative'] = self._generate_xpath_relative(element)

            # CSS Selector (combined)
            selectors['css_selector'] = self._generate_css_selector(element)

        except Exception as e:
            selectors['error'] = f"Selector generation error: {str(e)}"

        return selectors

    def _generate_xpath_absolute(self, element):
        """Generate absolute XPath to element"""
        try:
            js_code = """
            function getXPath(element) {
                if (element.id !== '')
                    return '//*[@id="' + element.id + '"]';
                if (element === document.body)
                    return '/html/body';

                var ix = 0;
                var siblings = element.parentNode.childNodes;
                for (var i = 0; i < siblings.length; i++) {
                    var sibling = siblings[i];
                    if (sibling === element)
                        return getXPath(element.parentNode) + '/' + element.tagName.toLowerCase() + '[' + (ix + 1) + ']';
                    if (sibling.nodeType === 1 && sibling.tagName === element.tagName)
                        ix++;
                }
            }
            return getXPath(arguments[0]);
            """
            return self.driver.execute_script(js_code, element)
        except:
            return None

    def _generate_xpath_relative(self, element):
        """Generate relative XPath using attributes"""
        try:
            element_id = element.get_attribute('id')
            if element_id:
                return f"//*[@id='{element_id}']"

            element_class = element.get_attribute('class')
            text = element.text.strip()

            if element_class and text:
                classes = ' and '.join([f"contains(@class,'{c}')" for c in element_class.split()])
                return f"//{element.tag_name}[{classes} and contains(text(),'{text[:30]}')]"
            elif element_class:
                classes = ' and '.join([f"contains(@class,'{c}')" for c in element_class.split()])
                return f"//{element.tag_name}[{classes}]"
            elif text:
                return f"//{element.tag_name}[contains(text(),'{text[:30]}')]"

            return None
        except:
            return None

    def _generate_css_selector(self, element):
        """Generate comprehensive CSS selector"""
        try:
            tag = element.tag_name
            element_id = element.get_attribute('id')
            if element_id:
                return f"{tag}#{element_id}"

            classes = element.get_attribute('class')
            if classes:
                class_selector = '.'.join(classes.strip().split())
                return f"{tag}.{class_selector}"

            # Fallback to tag with attributes
            attrs = []
            for attr in ['name', 'type', 'placeholder']:
                val = element.get_attribute(attr)
                if val:
                    attrs.append(f"[{attr}='{val}']")

            if attrs:
                return f"{tag}{''.join(attrs)}"

            return tag
        except:
            return None

    def _get_attributes(self, element):
        """Extract all relevant attributes from element"""
        attributes = {}
        try:
            # Standard attributes
            for attr in self.config.ELEMENT_ATTRIBUTES:
                if attr == 'data-*':
                    continue  # Handle separately
                value = element.get_attribute(attr)
                if value:
                    attributes[attr] = value

            # Get all attributes via JavaScript
            all_attrs = self.driver.execute_script(
                "var items = {}; "
                "for (index = 0; index < arguments[0].attributes.length; ++index) { "
                "items[arguments[0].attributes[index].name] = arguments[0].attributes[index].value }; "
                "return items;",
                element
            )
            attributes['all_attributes'] = all_attrs

        except Exception as e:
            attributes['error'] = str(e)

        return attributes

    def _get_data_attributes(self, element):
        """Extract all data-* attributes"""
        try:
            all_attrs = self.driver.execute_script(
                "var items = {}; "
                "for (index = 0; index < arguments[0].attributes.length; ++index) { "
                "var name = arguments[0].attributes[index].name; "
                "if (name.startsWith('data-')) { "
                "items[name] = arguments[0].attributes[index].value; }} "
                "return items;",
                element
            )
            return all_attrs
        except:
            return {}

    def _get_css_properties(self, element):
        """Get computed CSS properties"""
        css_props = {}
        try:
            for prop in self.config.CSS_PROPERTIES:
                value = element.value_of_css_property(prop)
                if value:
                    css_props[prop] = value
        except Exception as e:
            css_props['error'] = str(e)

        return css_props

    def _get_element_location(self, element):
        """Get element position on page"""
        try:
            location = element.location
            return {
                'x': location['x'],
                'y': location['y']
            }
        except:
            return {'x': None, 'y': None}

    def _get_element_size(self, element):
        """Get element dimensions"""
        try:
            size = element.size
            return {
                'width': size['width'],
                'height': size['height']
            }
        except:
            return {'width': None, 'height': None}

    def _get_visibility_info(self, element):
        """Get element visibility information"""
        try:
            return {
                'is_displayed': element.is_displayed(),
                'is_enabled': element.is_enabled(),
                'is_selected': element.is_selected() if element.tag_name in ['option', 'input'] else None
            }
        except:
            return {'is_displayed': None, 'is_enabled': None, 'is_selected': None}

    def _get_element_context(self, element):
        """Get parent and sibling context"""
        context = {}
        try:
            # Parent element
            parent = self.driver.execute_script("return arguments[0].parentNode;", element)
            if parent:
                context['parent_tag'] = parent.tag_name
                context['parent_id'] = parent.get_attribute('id')
                context['parent_class'] = parent.get_attribute('class')

            # Previous sibling
            prev_sibling = self.driver.execute_script(
                "return arguments[0].previousElementSibling;", element
            )
            if prev_sibling:
                context['prev_sibling_tag'] = prev_sibling.tag_name

            # Next sibling
            next_sibling = self.driver.execute_script(
                "return arguments[0].nextElementSibling;", element
            )
            if next_sibling:
                context['next_sibling_tag'] = next_sibling.tag_name

        except Exception as e:
            context['error'] = str(e)

        return context

    def _get_iframe_context(self):
        """Determine if we're inside an iframe"""
        try:
            iframe_level = self.driver.execute_script(
                "return (window.self !== window.top) ? 1 : 0;"
            )
            if iframe_level:
                iframe_id = self.driver.execute_script(
                    "return window.frameElement ? window.frameElement.id : null;"
                )
                return {
                    'in_iframe': True,
                    'iframe_id': iframe_id
                }
            return {'in_iframe': False}
        except:
            return {'in_iframe': False}

    def _test_selector_reliability(self, selectors):
        """Test if selectors can reliably locate the element"""
        reliability = {}

        # Test ID selector
        if 'id' in selectors:
            try:
                elements = self.driver.find_elements(By.ID, selectors['id'])
                reliability['id'] = {
                    'works': len(elements) > 0,
                    'unique': len(elements) == 1,
                    'count': len(elements)
                }
            except:
                reliability['id'] = {'works': False}

        # Test CSS selector
        if 'css_selector' in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selectors['css_selector'])
                reliability['css_selector'] = {
                    'works': len(elements) > 0,
                    'unique': len(elements) == 1,
                    'count': len(elements)
                }
            except:
                reliability['css_selector'] = {'works': False}

        # Test XPath
        if 'xpath_relative' in selectors and selectors['xpath_relative']:
            try:
                elements = self.driver.find_elements(By.XPATH, selectors['xpath_relative'])
                reliability['xpath_relative'] = {
                    'works': len(elements) > 0,
                    'unique': len(elements) == 1,
                    'count': len(elements)
                }
            except:
                reliability['xpath_relative'] = {'works': False}

        return reliability

    def detect_iframes(self):
        """Detect all iframes on the page"""
        try:
            iframes = self.driver.find_elements(By.TAG_NAME, 'iframe')
            iframe_data = []

            for idx, iframe in enumerate(iframes):
                iframe_info = {
                    'index': idx,
                    'id': iframe.get_attribute('id'),
                    'name': iframe.get_attribute('name'),
                    'src': iframe.get_attribute('src'),
                    'class': iframe.get_attribute('class'),
                    'width': iframe.size['width'],
                    'height': iframe.size['height']
                }
                iframe_data.append(iframe_info)

            return iframe_data
        except Exception as e:
            return [{'error': str(e)}]
