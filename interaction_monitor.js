
(function() {
    if (window.interactionMonitor) {
        return;
    }

    const DEBOUNCE_TIME = {
        SCROLL: 200,
        HOVER: 300,
    };

    let scrollTimeout;
    let hoverTimeout;

    function debounce(func, delay) {
        let timeout;
        return function(...args) {
            const context = this;
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(context, args), delay);
        };
    }

    function throttle(func, limit) {
        let inThrottle;
        return function(...args) {
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    // KMFK-inspired: Detect UUIDs and avoid them
    function isUUID(str) {
        if (!str) return false;
        // Match standard UUID pattern (8-4-4-4-12) or long hex strings (32+ chars)
        return /^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/i.test(str) ||
               /^[a-f0-9]{32,}$/i.test(str);
    }

    /**
     * Get sibling radio button labels for disambiguation (KMFK pattern)
     * Returns array of labels for all radio buttons in the same group
     */
    function getRadioButtonSiblings(radioElement) {
        const siblings = [];
        const role = radioElement.getAttribute('role');

        if (role === 'radio') {
            // ARIA radio buttons - find siblings by aria-label or text content
            const radioGroup = radioElement.closest('[role="radiogroup"]');
            if (radioGroup) {
                const allRadios = radioGroup.querySelectorAll('[role="radio"]');
                allRadios.forEach(radio => {
                    const label = radio.getAttribute('aria-label') || radio.textContent.trim();
                    if (label) siblings.push(label);
                });
            }
        } else if (radioElement.type === 'radio' && radioElement.name) {
            // Native radio buttons - find siblings by name attribute
            const allRadios = document.querySelectorAll(`input[type="radio"][name="${radioElement.name}"]`);
            allRadios.forEach(radio => {
                // Try to find associated label
                let label = '';
                if (radio.id) {
                    const labelElement = document.querySelector(`label[for="${radio.id}"]`);
                    if (labelElement) label = labelElement.textContent.trim();
                }
                if (!label) {
                    // Check if radio is inside a label
                    const parentLabel = radio.closest('label');
                    if (parentLabel) label = parentLabel.textContent.trim();
                }
                if (!label && radio.value) label = radio.value;
                if (label) siblings.push(label);
            });
        }

        return siblings;
    }

    function getCssSelector(el) {
        if (!(el instanceof Element)) return;
        const path = [];
        while (el.nodeType === Node.ELEMENT_NODE) {
            let selector = el.nodeName.toLowerCase();

            // KMFK Strategy: Skip UUID IDs, but use stable IDs
            if (el.id && !isUUID(el.id)) {
                selector += '#' + el.id;
                path.unshift(selector);
                break;
            } else {
                // Build path with nth-of-type (skip UUID IDs)
                let sib = el, nth = 1;
                while (sib = sib.previousElementSibling) {
                    if (sib.nodeName.toLowerCase() == selector)
                        nth++;
                }
                if (nth != 1)
                    selector += ":nth-of-type("+nth+")";
            }
            path.unshift(selector);
            el = el.parentNode;
        }
        return path.join(" > ");
    }

    function findBestSelector(el) {
        // KMFK-inspired: Prioritize stable attributes over brittle selectors

        // Priority 1: data-itemid (most stable, app-specific identifier)
        // CRITICAL: Check element AND parents (data-itemid often on parent!)
        let current = el;
        let depth = 0;
        const maxDepthForDataItemId = 3; // Check up to 3 levels

        while (current && depth < maxDepthForDataItemId) {
            const dataItemId = current.getAttribute('data-itemid');
            if (dataItemId) {
                // Found data-itemid! This is the most stable selector
                if (depth === 0) {
                    // On the element itself
                    return {
                        primary: `//*[@data-itemid='${dataItemId}']`,
                        tagWithId: null,
                        isParent: false,
                        depth: 0
                    };
                } else {
                    // On a parent - need to combine with child selector
                    // KMFK pattern: find parent by data-itemid, then find child by class+text
                    const childText = el.textContent ? el.textContent.trim() : '';
                    const childClass = el.getAttribute('class');
                    if (childClass && childClass.includes('cl-text') && childText) {
                        return {
                            primary: `//*[@data-itemid='${dataItemId}']//*[@class='cl-text' and normalize-space()='${childText}']`,
                            tagWithId: null,
                            isParent: true,
                            depth: depth
                        };
                    }
                    // Fallback: just use the parent's data-itemid
                    return {
                        primary: `//*[@data-itemid='${dataItemId}']`,
                        tagWithId: null,
                        isParent: true,
                        depth: depth
                    };
                }
            }
            current = current.parentElement;
            depth++;
        }

        // Priority 2: title attribute (semantic, stable)
        // CRITICAL: For combobox dropdowns, check PARENT for title (KMFK pattern)
        const role = el.getAttribute('role');
        const tagName = el.tagName.toLowerCase();
        let title = el.getAttribute('title');

        // Special handling for combobox dropdown text elements
        if (!title && role !== 'combobox') {
            // Check parent for title if current element has none
            let parent = el.parentElement;
            let parentDepth = 0;
            while (parent && parentDepth < 2) {
                const parentRole = parent.getAttribute('role');
                const parentTitle = parent.getAttribute('title');
                if (parentRole === 'combobox' && parentTitle) {
                    // Found combobox parent with title - use KMFK pattern
                    return {
                        primary: `//*[@role='combobox'][@title='${parentTitle}']`,
                        tagWithId: null,
                        isParent: true,
                        depth: parentDepth
                    };
                }
                parent = parent.parentElement;
                parentDepth++;
            }
        }

        if (title && title.length > 0) {
            // Combine with role for combobox (KMFK pattern)
            if (role === 'combobox') {
                return {
                    primary: `//*[@role='combobox'][@title='${title}']`,
                    tagWithId: null,
                    isParent: false,
                    depth: 0
                };
            }

            // Combine with class for more specificity
            const classAttr = el.getAttribute('class');
            if (classAttr && classAttr.includes('cl-')) {
                const stableClass = classAttr.split(' ').find(c => c.startsWith('cl-') && !isUUID(c));
                if (stableClass) {
                    return {
                        primary: `//${tagName}[contains(@class, '${stableClass}')][@title='${title}']`,
                        tagWithId: null,
                        isParent: false,
                        depth: 0
                    };
                }
            }
            return {
                primary: `//${tagName}[@title='${title}']`,
                tagWithId: null,
                isParent: false,
                depth: 0
            };
        }

        // Priority 3: alt attribute (for images)
        const alt = el.getAttribute('alt');
        if (alt && tagName === 'img') {
            return {
                primary: `//img[@alt='${alt}']`,
                tagWithId: null,
                isParent: false,
                depth: 0
            };
        }

        // Priority 4: role + text content (ARIA-based, KMFK style with normalize-space)
        const text = el.textContent ? el.textContent.trim() : '';
        if (role && text && text.length > 0 && text.length < 50) {
            // KMFK uses normalize-space() for robust text matching
            return {
                primary: `//*[@role='${role}' and normalize-space()='${text}']`,
                tagWithId: null,
                isParent: false,
                depth: 0
            };
        }

        // Priority 5: aria-label (stable semantic attribute)
        const ariaLabel = el.getAttribute('aria-label');
        if (ariaLabel) {
            return {
                primary: `//*[@aria-label='${ariaLabel}']`,
                tagWithId: null,
                isParent: false,
                depth: 0
            };
        }

        // Priority 6: Stable ID (non-UUID) in element or parent
        current = el;
        depth = 0;
        const maxDepth = 3; // Reduced depth - prefer direct selectors
        while (current && depth < maxDepth) {
            if (current.id && !isUUID(current.id)) {
                if (depth === 0) {
                    return {
                        primary: `#${current.id}`,
                        tagWithId: `${current.tagName.toLowerCase()}#${current.id}`,
                        isParent: false,
                        depth: 0
                    };
                } else {
                    // Parent has stable ID - use descendant selector
                    return {
                        primary: `#${current.id} ${tagName}`,
                        tagWithId: null,
                        isParent: true,
                        depth: depth
                    };
                }
            }
            current = current.parentElement;
            depth++;
        }

        // Priority 7: Stable class + text (like KMFK's cl-text strategy with normalize-space)
        const classAttr = el.getAttribute('class');
        if (classAttr && classAttr.includes('cl-') && text && text.length > 0 && text.length < 50) {
            const stableClass = classAttr.split(' ').find(c => c.startsWith('cl-') && !isUUID(c));
            if (stableClass) {
                // KMFK pattern: exact class match + normalize-space for text
                if (stableClass === 'cl-text' && text.length < 30) {
                    // Special case: exact match for cl-text elements (like menu items)
                    return {
                        primary: `//${tagName}[@class='${stableClass}' and normalize-space()='${text}']`,
                        tagWithId: null,
                        isParent: false,
                        depth: 0
                    };
                }
                return {
                    primary: `//${tagName}[contains(@class, '${stableClass}') and normalize-space()='${text}']`,
                    tagWithId: null,
                    isParent: false,
                    depth: 0
                };
            }
        }

        // Fallback: CSS selector (may contain UUIDs but better than nothing)
        return {
            primary: getCssSelector(el),
            tagWithId: null,
            isParent: false,
            depth: 0
        };
    }

    function recordInteraction(event) {
        if (!window.recordedInteractions) {
            window.recordedInteractions = [];
        }
        window.recordedInteractions.push(event);

        // Also store in localStorage to survive page reloads
        try {
            const stored = localStorage.getItem('_recorder_events');
            const events = stored ? JSON.parse(stored) : [];
            events.push(event);
            localStorage.setItem('_recorder_events', JSON.stringify(events));
        } catch (e) {
            // localStorage might be disabled
        }
    }

    const eventHandlers = {
        click: (event) => {
            handleIframeSwitch(event);

            const target = event.target;
            const bestSelector = findBestSelector(target);

            // KMFK-inspired: Generate multiple selector strategies
            const cssSelector = getCssSelector(target);
            const ariaLabel = target.getAttribute('aria-label');
            const role = target.getAttribute('role');
            const textContent = target.textContent ? target.textContent.trim().substring(0, 30) : '';

            // Build bestSelector (ARIA/role-based XPath or CSS)
            let bestSel = bestSelector.primary;
            if (ariaLabel) {
                bestSel = `[aria-label='${ariaLabel.replace(/'/g, "\\'")}']`;
            } else if (role && textContent) {
                bestSel = `//*[@role='${role}' and contains(text(), '${textContent.replace(/'/g, "\\'")}')]`;
            } else if (target.id && !isUUID(target.id)) {
                bestSel = `#${target.id}`;
            }

            // KMFK-inspired: Capture sibling labels for ARIA radio button disambiguation
            const siblingLabels = (role === 'radio') ? getRadioButtonSiblings(target) : [];

            // CRITICAL FIX: Match element_inspector.py structure with nested 'selectors' object
            recordInteraction({
                type: 'click',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tag_name: target.tagName.toLowerCase(),  // Match Python snake_case
                    text: target.innerText ? target.innerText.substring(0, 100) : '',
                    selectors: {  // NESTED OBJECT - matches log_writer.py expectations
                        id: (target.id && !isUUID(target.id)) ? target.id : null,
                        css_selector: cssSelector,
                        xpath_relative: bestSel.startsWith('//') ? bestSel : null,
                        css_by_id: (target.id && !isUUID(target.id)) ? `#${target.id}` : null,
                        css_by_class: target.className ? `.${target.className.split(' ').join('.')}` : null,
                        aria_label: ariaLabel || null,
                        role: role || null,
                        best_selector: bestSel  // KMFK multi-strategy selector
                    },
                    attributes: {
                        href: target.href || null,
                        class: target.className || null,
                        role: role || null,
                        'aria-label': ariaLabel || null
                    }
                },
                payload: {
                    x: event.clientX,
                    y: event.clientY,
                    button: event.button,
                    sibling_labels: siblingLabels.length > 0 ? siblingLabels : undefined  // KMFK disambiguation
                }
            });
        },

        input: (event) => {
            handleIframeSwitch(event);

            const target = event.target;
            const bestSelector = findBestSelector(target);
            const cssSelector = getCssSelector(target);

            // CRITICAL FIX: Match element_inspector.py structure
            recordInteraction({
                type: 'input',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tag_name: target.tagName.toLowerCase(),
                    text: target.value || '',
                    selectors: {
                        id: (target.id && !isUUID(target.id)) ? target.id : null,
                        name: target.name || null,
                        css_selector: cssSelector,
                        xpath_relative: bestSelector.primary.startsWith('//') ? bestSelector.primary : null,
                        css_by_id: (target.id && !isUUID(target.id)) ? `#${target.id}` : null,
                        css_by_name: target.name ? `[name='${target.name}']` : null,
                        placeholder: target.placeholder || null,
                        best_selector: bestSelector.primary
                    },
                    attributes: {
                        type: target.type || null,
                        placeholder: target.placeholder || null,
                        name: target.name || null
                    }
                },
                payload: {
                    value: target.value,
                    checked: target.checked
                }
            });
        },

        change: (event) => {
            handleIframeSwitch(event);

            const target = event.target;
            const bestSelector = findBestSelector(target);
            const cssSelector = getCssSelector(target);

            // Handle SELECT dropdown changes
            if (target.tagName === 'SELECT') {
                const selectedOption = target.options[target.selectedIndex];
                const allOptions = Array.from(target.options).map(opt => ({
                    value: opt.value,
                    text: opt.text,
                    index: opt.index
                }));

                // CRITICAL FIX: Match element_inspector.py structure
                recordInteraction({
                    type: 'select',
                    timestamp: new Date().toISOString(),
                    url: window.location.href,
                    target: {
                        tag_name: target.tagName.toLowerCase(),
                        text: selectedOption ? selectedOption.text : '',
                        selectors: {
                            id: (target.id && !isUUID(target.id)) ? target.id : null,
                            name: target.name || null,
                            css_selector: cssSelector,
                            xpath_relative: bestSelector.primary.startsWith('//') ? bestSelector.primary : null,
                            css_by_id: (target.id && !isUUID(target.id)) ? `#${target.id}` : null,
                            css_by_name: target.name ? `[name='${target.name}']` : null,
                            best_selector: bestSelector.primary
                        },
                        attributes: {
                            name: target.name || null
                        }
                    },
                    payload: {
                        selectedValue: selectedOption ? selectedOption.value : null,
                        selectedText: selectedOption ? selectedOption.text : null,
                        selectedIndex: target.selectedIndex,
                        allOptions: allOptions,
                        optionsCount: target.options.length
                    }
                });
            }
            // Handle checkbox/radio changes
            else if (target.type === 'checkbox' || target.type === 'radio') {
                // KMFK-inspired: Capture sibling labels for radio button disambiguation
                const siblingLabels = target.type === 'radio' ? getRadioButtonSiblings(target) : [];

                // CRITICAL FIX: Match element_inspector.py structure
                recordInteraction({
                    type: 'change',
                    timestamp: new Date().toISOString(),
                    url: window.location.href,
                    target: {
                        tag_name: target.tagName.toLowerCase(),
                        text: target.value || '',
                        selectors: {
                            id: (target.id && !isUUID(target.id)) ? target.id : null,
                            name: target.name || null,
                            css_selector: cssSelector,
                            xpath_relative: bestSelector.primary.startsWith('//') ? bestSelector.primary : null,
                            css_by_id: (target.id && !isUUID(target.id)) ? `#${target.id}` : null,
                            css_by_name: target.name ? `[name='${target.name}']` : null,
                            type: target.type,
                            best_selector: bestSelector.primary
                        },
                        attributes: {
                            type: target.type,
                            name: target.name || null
                        }
                    },
                    payload: {
                        checked: target.checked,
                        value: target.value,
                        sibling_labels: siblingLabels  // KMFK disambiguation
                    }
                });
            }
        },

        scroll: throttle((event) => {
            // CRITICAL FIX: Match element_inspector.py structure (minimal for window scroll)
            recordInteraction({
                type: 'scroll',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tag_name: 'window',
                    text: '',
                    selectors: {
                        id: null,
                        css_selector: null,
                        xpath_relative: null
                    }
                },
                payload: {
                    scrollX: window.scrollX,
                    scrollY: window.scrollY
                }
            });
        }, DEBOUNCE_TIME.SCROLL),

        mouseover: debounce((event) => {
            const target = event.target;
            const cssSelector = getCssSelector(target);
            const bestSelector = findBestSelector(target);
            const ariaLabel = target.getAttribute('aria-label');
            const role = target.getAttribute('role');

            // CRITICAL FIX: Match element_inspector.py structure
            recordInteraction({
                type: 'hover',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tag_name: target.tagName ? target.tagName.toLowerCase() : null,
                    text: target.innerText ? target.innerText.substring(0, 100) : '',
                    selectors: {
                        id: (target.id && !isUUID(target.id)) ? target.id : null,
                        css_selector: cssSelector,
                        xpath_relative: bestSelector.primary.startsWith('//') ? bestSelector.primary : null,
                        css_by_id: (target.id && !isUUID(target.id)) ? `#${target.id}` : null,
                        aria_label: ariaLabel || null,
                        role: role || null,
                        best_selector: bestSelector.primary
                    },
                    attributes: {
                        role: role || null,
                        'aria-label': ariaLabel || null
                    }
                },
                payload: {}  // Empty payload for hover events
            });
        }, DEBOUNCE_TIME.HOVER),

        keydown: (event) => {
            recordInteraction({
                type: 'keydown',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: event.target.tagName,
                    selector: getCssSelector(event.target)
                },
                payload: {
                    key: event.key,
                    code: event.code,
                    ctrlKey: event.ctrlKey,
                    shiftKey: event.shiftKey,
                    altKey: event.altKey,
                    metaKey: event.metaKey
                }
            });
        }
    };

    // ========================================================================
    // Iframe Context Tracking
    // ========================================================================

    let currentIframePath = [];

    function getIframeIdentifier(iframeElement) {
        if (iframeElement.name) {
            return { type: 'name', value: iframeElement.name };
        }
        if (iframeElement.id) {
            return { type: 'id', value: iframeElement.id };
        }

        // Fallback to index-based identification
        const parentDoc = iframeElement.ownerDocument;
        if (parentDoc) {
            const iframes = Array.from(parentDoc.getElementsByTagName('iframe'));
            const index = iframes.indexOf(iframeElement);
            if (index !== -1) {
                return { type: 'index', value: index };
            }
        }
        return null;
    }

    function getIframePath(targetWindow) {
        const path = [];
        if (targetWindow === window.top) {
            return path; // Empty path = top-level document
        }

        let currentWindow = targetWindow;
        while (currentWindow !== window.top) {
            try {
                const parentWindow = currentWindow.parent;
                const frameElement = Array.from(parentWindow.document.getElementsByTagName('iframe')).find(
                    frame => frame.contentWindow === currentWindow
                );

                if (frameElement) {
                    const identifier = getIframeIdentifier(frameElement);
                    if (identifier) {
                        path.unshift(identifier);
                    }
                }
                currentWindow = parentWindow;
            } catch (e) {
                // Cross-origin error - stop traversal
                break;
            }
        }
        return path;
    }

    function handleIframeSwitch(event) {
        const target = event.target;
        const ownerDoc = target.ownerDocument;
        if (!ownerDoc) return;

        const targetWindow = ownerDoc.defaultView;
        if (!targetWindow) return;

        const newPath = getIframePath(targetWindow);

        if (JSON.stringify(newPath) !== JSON.stringify(currentIframePath)) {
            recordInteraction({
                type: 'iframe_switch',
                timestamp: new Date().toISOString(),
                url: targetWindow.location.href,
                payload: {
                    path: newPath,
                    switchToDefault: newPath.length === 0
                }
            });
            currentIframePath = newPath;
        }
    }

    // ========================================================================
    // Custom Dropdown (combobox/listbox) Interaction Tracking
    // ========================================================================

    let activeCustomDropdown = null;

    function cleanupActiveDropdown() {
        if (activeCustomDropdown) {
            if (activeCustomDropdown.observer) {
                activeCustomDropdown.observer.disconnect();
            }
            activeCustomDropdown = null;
        }
    }

    function handleOptionClick(option) {
        if (!activeCustomDropdown) return;

        const selectedOptionText = option.textContent.trim();
        const selectedOptionSelector = getCssSelector(option);

        let listbox = null;
        const controlledId = activeCustomDropdown.button.getAttribute('aria-controls');

        // Strategy 1: Use aria-controls to find the listbox
        if (controlledId) {
            const controlledElement = document.getElementById(controlledId);
            if (controlledElement && controlledElement.getAttribute('role') === 'listbox' && controlledElement.contains(option)) {
                listbox = controlledElement;
            }
        }

        // Strategy 2: Fallback to traversing the DOM upwards
        if (!listbox) {
            listbox = option.closest('[role="listbox"]');
        }

        let availableOptions = [];
        if (listbox) {
            const options = listbox.querySelectorAll('[role="option"]');
            availableOptions = Array.from(options).map(opt => ({
                text: opt.textContent.trim(),
                selector: getCssSelector(opt)
            }));
        }

        // CRITICAL FIX: Match element_inspector.py structure with nested selectors
        const buttonBestSelector = findBestSelector(activeCustomDropdown.button);
        const optionBestSelector = findBestSelector(option);
        const buttonTitle = activeCustomDropdown.button.getAttribute('title');
        const buttonAriaLabel = activeCustomDropdown.button.getAttribute('aria-label');

        recordInteraction({
            type: 'custom_dropdown_select',
            timestamp: new Date().toISOString(),
            url: window.location.href,
            target: {
                tag_name: activeCustomDropdown.button.tagName.toLowerCase(),
                text: selectedOptionText,
                selectors: {
                    id: (activeCustomDropdown.button.id && !isUUID(activeCustomDropdown.button.id)) ? activeCustomDropdown.button.id : null,
                    css_selector: getCssSelector(activeCustomDropdown.button),
                    best_selector: buttonBestSelector.primary,
                    title: buttonTitle,
                    aria_label: buttonAriaLabel,
                    role: 'combobox'
                },
                attributes: {
                    role: 'combobox',
                    title: buttonTitle,
                    'aria-label': buttonAriaLabel
                }
            },
            payload: {
                dropdownButtonSelector: buttonBestSelector.primary,
                selectedOptionText: selectedOptionText,
                selectedOptionSelector: optionBestSelector.primary,
                selectedOptionCssSelector: getCssSelector(option),
                availableOptions: availableOptions,
                optionsCount: availableOptions.length
            }
        });

        cleanupActiveDropdown();
    }

    function handleComboboxClick(combobox) {
        // If another dropdown was already being tracked, clean it up first
        if (activeCustomDropdown && activeCustomDropdown.button !== combobox) {
            cleanupActiveDropdown();
        }

        // If the same combobox is clicked again, let the observer handle it
        if (activeCustomDropdown) return;

        const bestSelector = findBestSelector(combobox);
        activeCustomDropdown = {
            button: combobox,
            buttonSelector: bestSelector.primary,
            observer: null,
        };

        const observer = new MutationObserver((mutationsList) => {
            for (const mutation of mutationsList) {
                if (mutation.type === 'attributes' && mutation.attributeName === 'aria-expanded') {
                    const isExpanded = combobox.getAttribute('aria-expanded') === 'true';
                    if (!isExpanded) {
                        // Dropdown was closed without a selection
                        cleanupActiveDropdown();
                    }
                }
            }
        });

        observer.observe(combobox, { attributes: true });
        activeCustomDropdown.observer = observer;
    }

    function handleDropdownInteraction(event) {
        const target = event.target;

        // KMFK Strategy: Search aggressively for custom dropdowns (not just exact role matches)
        const combobox = target.closest('[role="combobox"]') ||
                         target.closest('[aria-haspopup="listbox"]') ||
                         target.closest('div[class*="combobox"]') ||
                         target.closest('div[class*="dropdown"]') ||
                         target.closest('div[class*="select"]');

        const option = target.closest('[role="option"]') ||
                       target.closest('li[class*="option"]') ||
                       target.closest('div[class*="option"]');

        // Check if we're clicking inside a listbox (option selection without tracking button)
        const listbox = target.closest('[role="listbox"]');

        if (combobox) {
            handleComboboxClick(combobox);
        } else if (option && (activeCustomDropdown || listbox)) {
            handleOptionClick(option);
        } else if (listbox && !activeCustomDropdown) {
            // User clicked option before clicking button - infer dropdown context (KMFK-inspired)
            console.warn('[Recorder] Option clicked without tracking combobox - trying to infer');
            const listboxId = listbox.id;
            if (listboxId) {
                const relatedCombobox = document.querySelector(`[aria-controls="${listboxId}"]`);
                if (relatedCombobox) {
                    activeCustomDropdown = {
                        button: relatedCombobox,
                        buttonSelector: getCssSelector(relatedCombobox),
                        observer: null
                    };
                    handleOptionClick(option);
                }
            }
        }
    }

    const observer = new MutationObserver((mutations) => {
        mutations.forEach(mutation => {
            if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                recordInteraction({
                    type: 'dom_change',
                    timestamp: new Date().toISOString(),
                    url: window.location.href,
                    payload: {
                        addedNodes: mutation.addedNodes.length,
                        removedNodes: mutation.removedNodes.length
                    }
                });
            }
        });
    });

    function start() {
        document.addEventListener('click', eventHandlers.click, { capture: true });
        document.addEventListener('input', eventHandlers.input, { capture: true });
        document.addEventListener('change', eventHandlers.change, { capture: true });
        document.addEventListener('keydown', eventHandlers.keydown, { capture: true });
        window.addEventListener('scroll', eventHandlers.scroll, { capture: true });
        document.addEventListener('mouseover', eventHandlers.mouseover, { capture: true });

        // Custom dropdown tracking
        document.addEventListener('click', handleDropdownInteraction, { capture: true });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        window.interactionMonitor = {
            stop: () => {
                document.removeEventListener('click', eventHandlers.click, true);
                document.removeEventListener('input', eventHandlers.input, true);
                document.removeEventListener('change', eventHandlers.change, true);
                document.removeEventListener('keydown', eventHandlers.keydown, true);
                window.removeEventListener('scroll', eventHandlers.scroll, true);
                document.removeEventListener('mouseover', eventHandlers.mouseover, true);
                document.removeEventListener('click', handleDropdownInteraction, true);
                observer.disconnect();
                cleanupActiveDropdown();
                delete window.interactionMonitor;
            }
        };
    }

    start();
})();
