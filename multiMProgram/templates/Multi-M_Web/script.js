document.addEventListener("DOMContentLoaded", () => {
    // Declare variables at the top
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

    // Function to add a condition
    const addCondition = () => {
        const condition = conditionDropdown.value;
        if (condition && !selectedConditions.includes(condition)) {
            selectedConditions.push(condition);
            displaySelectedConditions();
        }
        conditionDropdown.value = '';
    };

    // Event listener for add button
    addConditionButton.addEventListener("click", addCondition);

    // Display selected conditions
    const displaySelectedConditions = () => {
        selectedConditionsContainer.innerHTML = '';
        selectedConditions.forEach((condition, index) => {
            const conditionElement = document.createElement("span");
            conditionElement.classList.add("condition-tag");
            const conditionText = document.createTextNode(condition + " ");
            conditionElement.appendChild(conditionText);
            const removeIcon = document.createElement("span");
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

    // Apply conditions and fetch data
    const applyConditions = () => {
        if (selectedConditions.length === 0) {
            textOutput.innerHTML = "<p>No conditions selected.</p>";
            return;
        }

        // Display loading message on each tab
        textOutput.innerHTML = "<p>Loading data...</p>";
        textExtractionOutput.innerHTML = "<p>Loading data...</p>";
        chemicalsMentionedOutput.innerHTML = "<p>Loading data...</p>";
        matcherOutput.innerHTML = "<p>Loading data...</p>";
        contraindicationsOutput.innerHTML = "<p>Loading data...</p>";

        fetch(`${BASE_URL}/get_tab_data`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ conditions: selectedConditions })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! Status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (data.error) {
                const errorMsg = `<p>Error: ${data.error}</p>`;
                textOutput.innerHTML = errorMsg;
                textExtractionOutput.innerHTML = errorMsg;
                chemicalsMentionedOutput.innerHTML = errorMsg;
                matcherOutput.innerHTML = errorMsg;
                contraindicationsOutput.innerHTML = errorMsg;
            } else {
                // Populate data for each tab OR No data available
                textOutput.innerHTML = data.text || "<p>No data available</p>";
                textExtractionOutput.innerHTML = data.text_extraction || "<p>No data available</p>";
                chemicalsMentionedOutput.innerHTML = data.chemicals || "<p>No data available</p>";
                matcherOutput.innerHTML = data.matcher || "<p>No data available</p>";
                contraindicationsOutput.innerHTML = data.contraindications || "<p>No data available</p>";
            }
        })
        .catch(err => {
            const errorMsg = `<p>Error: Unable to fetch data. ${err.message}</p>`;
            textOutput.innerHTML = errorMsg;
            textExtractionOutput.innerHTML = errorMsg;
            chemicalsMentionedOutput.innerHTML = errorMsg;
            matcherOutput.innerHTML = errorMsg;
            contraindicationsOutput.innerHTML = errorMsg;
        });
    };
    
    // Event listener for apply button
    applyButton.addEventListener("click", applyConditions);
});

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
    }

    // Show the current tab and add an "active" class to the clicked tab
    const currentTab = document.getElementById(tabName.toLowerCase().replace(/\s+/g, '-'));
    if (currentTab) {
        currentTab.style.display = "block";
    }
    evt.currentTarget.className += " active";
}
