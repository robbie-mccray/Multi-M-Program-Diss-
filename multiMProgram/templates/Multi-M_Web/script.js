document.addEventListener("DOMContentLoaded", () => {
    // Element references for condition UI and output sections
    const conditionDropdown = document.getElementById("condition-dropdown");
    const addConditionButton = document.getElementById("add-condition");
    const selectedConditionsContainer = document.getElementById("selected-conditions");
    const applyButton = document.getElementById("apply-button");
    const textOutput = document.getElementById("text-output");
    const textExtractionOutput = document.getElementById("text-extraction-output");
    const chemicalsMentionedOutput = document.getElementById("chemicals-mentioned-output");
    const matcherOutput = document.getElementById("matcher-output");
    const contraindicationsOutput = document.getElementById("contraindications-output");

    const BASE_URL = "http://127.0.0.1:5000";

    let selectedConditions = [];

    const priorityTypes = new Set([
        "T109", // Organic Chemical
        "T121", // Pharmacologic Substance
        "T125", // Hormone
        "T127", // Vitamin
        "T195", // Antibiotic
        "T197", // Inorganic Chemical
        "T200", // Clinical Drug
    ]);

    // Adds a selected condition to the list if it's not already present
    const addCondition = () => {
        const condition = conditionDropdown.value;
        if (condition && !selectedConditions.includes(condition)) {
            selectedConditions.push(condition);
            displaySelectedConditions();
        }
        conditionDropdown.value = '';
    };
    addConditionButton.addEventListener("click", addCondition);

    // Renders selected conditions as dismissible tags
    const displaySelectedConditions = () => {
        selectedConditionsContainer.innerHTML = '';
        selectedConditions.forEach((condition, index) => {
            const conditionElement = document.createElement("span");
            conditionElement.classList.add("condition-tag");
            const conditionText = document.createTextNode(condition + " ");
            conditionElement.appendChild(conditionText);
            const removeIcon = document.createElement("button");
            removeIcon.type = "button";
            removeIcon.className = "tag-remove";
            removeIcon.setAttribute("aria-label", `Remove ${condition}`);
            removeIcon.innerText = "✕";
            removeIcon.onclick = () => removeCondition(index);
            conditionElement.appendChild(removeIcon);
            selectedConditionsContainer.appendChild(conditionElement);
        });
    };

    // Function to remove a condition
    const removeCondition = (index) => {
        selectedConditions.splice(index, 1);
        displaySelectedConditions();
    };

    // Open the default tab on page load
    const defaultOpen = document.getElementById("defaultOpen");
    if (defaultOpen) {
        defaultOpen.click();
    }

    // Sends selected conditions to the backend and updates all tab content
    const applyConditions = () => {
        if (selectedConditions.length === 0) {
            const noSelectionMsg = '<p class="empty-state">No conditions selected. Add one or more conditions above first.</p>';
            textOutput.innerHTML = noSelectionMsg;
            textExtractionOutput.innerHTML = noSelectionMsg;
            chemicalsMentionedOutput.innerHTML = noSelectionMsg;
            matcherOutput.innerHTML = noSelectionMsg;
            contraindicationsOutput.innerHTML = noSelectionMsg;
            return;
        }

        // Display loading message on each tab
        const loadingMsg = '<div class="loading"><span class="spinner" aria-hidden="true"></span>Loading data…</div>';
        textOutput.innerHTML = loadingMsg;
        textExtractionOutput.innerHTML = loadingMsg;
        chemicalsMentionedOutput.innerHTML = loadingMsg;
        matcherOutput.innerHTML = loadingMsg;
        contraindicationsOutput.innerHTML = loadingMsg;

        // Disable Apply while a request is in progress
        applyButton.disabled = true;
        applyButton.textContent = "Loading…";

        // Attempts Communication with backend
        fetch(`${BASE_URL}/get_tab_data`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ conditions: selectedConditions })
        })
        .then(async response => {
            if (!response.ok) {
                // Show the server's own message if it sent one (e.g. "Server is still loading...")
                let message = `HTTP error! Status: ${response.status}`;
                try {
                    const body = await response.json();
                    if (body.error) message = body.error;
                } catch (e) { /* response wasn't JSON - keep the status message */ }
                throw new Error(message);
            }
            return response.json();
        })
        // Build HTML for each tab’s output based on server response
        // Populates tab sections like "Text", "Chemicals Mentioned", etc.
        .then(data => {
            if (data.error) {
                const errorMsg = `<p class="message error">Error: ${data.error}</p>`;
                textOutput.innerHTML = errorMsg;
                textExtractionOutput.innerHTML = errorMsg;
                chemicalsMentionedOutput.innerHTML = errorMsg;
                matcherOutput.innerHTML = errorMsg;
                contraindicationsOutput.innerHTML = errorMsg;
            } else {
                // Dynamically build and insert HTML for each condition in each tab
                // TEXT SECTION
                let textHTML = "";
                for (const condition in data.text) {
                    textHTML += `
                        <div class="condition-box">
                            <h4>${condition}</h4>
                            <p>${data.text[condition] || "No data available"}</p>
                        </div>
                    `;
                }
                textOutput.innerHTML = textHTML;

                // TEXT EXTRACTION SECTION
                let extractionHTML = "";
                const extractionContent = data.text_extraction;

                for (const condition in extractionContent) {
                    const headers = extractionContent[condition];
                    let sectionHTML = "";

                    for (const header in headers) {
                        sectionHTML += `
                            <h5>${header}</h5>
                            <p>${headers[header]}</p>
                        `;
                    }

                    extractionHTML += `
                        <div class="condition-box">
                            <h4>${condition}</h4>
                            ${sectionHTML || "<p>No relevant sections found.</p>"}
                        </div>
                    `;
                }

                textExtractionOutput.innerHTML = extractionHTML || "<p>No data available</p>";

                // CHEMICALS MENTIONED SECTION
                let chemicalsHTML = "";

                for (const condition in data.chemicals) {
                    const entries = data.chemicals[condition];

                    let content = "";

                    if (Array.isArray(entries)) {
                        entries.forEach(entry => {
                            const { text, umls } = entry;
                            let umlsInfo = "";
                            
                            // Priority UMLS semantic types are coloured green and umls info is appended
                            umls.forEach(link => {
                                const isPriority = link.types.some(type => priorityTypes.has(type)); // Check if priority
                                const cls = isPriority ? 'class="priority"' : ''; // Highlight if priority
                                umlsInfo += `<li ${cls}>${link.name} (${link.cui}) [${link.types.join(', ')}]</li>`; // Append list item
                            });

                            // Append a new div with the term and its associated UMLS info
                            content += `
                                <div class="chemical-entry">
                                    <strong>${text}</strong>
                                    <ul>${umlsInfo}</ul>
                                </div>
                            `;
                        });
                    } else {
                        content = `<p>${entries}</p>`; // Handles "No chemicals mentioned" fallback
                    }

                    chemicalsHTML += `
                        <div class="condition-box">
                            <h4>${condition}</h4>
                            ${content}
                        </div>
                    `;
                }

                chemicalsMentionedOutput.innerHTML = chemicalsHTML;

                // MATCHER SECTION
                let matcherHTML = "";
                for (const condition in data.matcher) {
                    const sectionMap = data.matcher[condition];
                    let sectionHTML = "";
                
                    for (const header in sectionMap) {
                        sectionHTML += `
                            <h5>${header}</h5>
                            <p>${sectionMap[header]}</p>
                        `;
                    }
                
                    matcherHTML += `
                        <div class="condition-box">
                            <h4>${condition}</h4>
                            ${sectionHTML || "<p>No relevant matches found.</p>"}
                        </div>
                    `;
                }            
                
                matcherOutput.innerHTML = matcherHTML;

                // CONTRAINDICATIONS SECTION
                let contraindicationsHTML = "";
                for (const condition in data.contraindications) {
                    const entries = data.contraindications[condition];
                    
                    let content = "";

                    if (Array.isArray(entries)) {
                        entries.forEach(entry => {
                            // Severity shown as a coloured badge (styled in styles.css)
                            const severity = entry.severity.toLowerCase();
                            const badgeClass = ["high", "moderate", "low"].includes(severity) ? severity : "unknown";

                            const agentList = entry.agents.map(agent => `<li>${agent}</li>`).join("");

                            content += `
                                <div class="contra-entry">
                                    <p class="contra-title">
                                        <span>With ${entry.with}</span>
                                        <span class="badge badge-${badgeClass}">${entry.severity}</span>
                                    </p>
                                    <dl>
                                        <dt>Type</dt><dd>${entry.type}</dd>
                                        <dt>Agents</dt><dd><ul>${agentList}</ul></dd>
                                        <dt>Explanation</dt><dd>${entry.explanation}</dd>
                                    </dl>
                                </div>
                            `;
                        });
                    } else {
                        content = `<p>${entries}</p>`;
                    }

                    contraindicationsHTML += `
                        <div class="condition-box">
                            <h4>${condition}</h4>
                            ${content}
                        </div>
                    `;
                }
                contraindicationsOutput.innerHTML = contraindicationsHTML;
            }
        })
        .catch(err => {
            const errorMsg = `<p class="message error">Error: Unable to fetch data. ${err.message}</p>`;
            textOutput.innerHTML = errorMsg;
            textExtractionOutput.innerHTML = errorMsg;
            chemicalsMentionedOutput.innerHTML = errorMsg;
            matcherOutput.innerHTML = errorMsg;
            contraindicationsOutput.innerHTML = errorMsg;
        })
        .finally(() => {
            // Re-enable Apply once the request has finished
            applyButton.disabled = false;
            applyButton.textContent = "Apply";
        });
    };
    
    // Event listener for apply button
    applyButton.addEventListener("click", applyConditions);
});

// Handles tab switching based on the clicked tab name
window.openTab = function(evt, tabName) {
    var i, tabcontent, tablinks;

    // Get all elements with class="tabcontent" and hide them
    tabcontent = document.getElementsByClassName("tabcontent");
    for (i = 0; i < tabcontent.length; i++) {
        tabcontent[i].style.display = "none";
    }

    // Get all elements with class="tablinks" and remove the class "active"
    tablinks = document.getElementsByClassName("tablinks");
    for (i = 0; i < tablinks.length; i++) {
        tablinks[i].className = tablinks[i].className.replace(" active", "");
        tablinks[i].setAttribute("aria-selected", "false");
    }

    // Show the current tab and add an "active" class to the clicked tab
    const currentTab = document.getElementById(tabName.toLowerCase().replace(/\s+/g, '-'));
    if (currentTab) {
        currentTab.style.display = "block";
    }
    evt.currentTarget.className += " active";
    evt.currentTarget.setAttribute("aria-selected", "true");
}
