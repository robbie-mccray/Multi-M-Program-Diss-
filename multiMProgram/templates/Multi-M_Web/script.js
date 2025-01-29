// Filename: script.js
// Creator: Robbie McCray

document.addEventListener("DOMContentLoaded", () => {
    const conditionDropdown = document.getElementById("condition-dropdown");
    const addConditionButton = document.getElementById("add-condition");
    const selectedConditionsContainer = document.getElementById("selected-conditions");
    const applyButton = document.getElementById("apply-button");
    const treatmentOutput = document.getElementById("treatment-output");
    const alertOutput = document.getElementById("alert-output");

    const BASE_URL = "http://127.0.0.1:5000";

    let selectedConditions = [];

    // Function to add a condition
    const addCondition = () => {
        const condition = conditionDropdown.value;
        if (condition && !selectedConditions.includes(condition)) {
            selectedConditions.push(condition);
            displaySelectedConditions();
        }
        conditionDropdown.value = '';  // Reset dropdown to prompt
    };

    // Display selected conditions
    const displaySelectedConditions = () => {
        selectedConditionsContainer.innerHTML = '';
        selectedConditions.forEach((condition, index) => {
            const conditionElement = document.createElement("span");
            conditionElement.classList.add("condition-tag");

            // Add the condition name text
            const conditionText = document.createTextNode(condition + " ");
            conditionElement.appendChild(conditionText);

            // Create and style the "X" for removal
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

    // Event listener for add button
    addConditionButton.addEventListener("click", addCondition);

    // Function to apply conditions and fetch suggestions
    const applyConditions = () => {
        treatmentOutput.innerHTML = "<p>Loading suggestions...</p>";
        alertOutput.innerHTML = "";

        fetch('${BASE_URL}/suggest_treatment', {  // ✅ Make sure this matches backend route
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ conditions: selectedConditions }) // Send conditions to backend
        })
        .then(response => {
            // Check if the response is valid
            if (!response.ok) {
                throw new Error(`HTTP error! Status: ${response.status}`);
            }
            return response.json(); // Parse JSON response
        })
        .then(data => {
            if (data.error) {
                treatmentOutput.innerHTML = `<p>Error: ${data.error}</p>`;
            } else {
                // Display treatments
                const treatmentEntries = Object.entries(data.treatments)
                    .map(([condition, treatment]) => `<li>${condition}: ${treatment}</li>`)
                    .join('');
                treatmentOutput.innerHTML = `<ul>${treatmentEntries}</ul>`;

                // Display alerts
                if (data.alerts && data.alerts.length > 0) {
                    const alertEntries = data.alerts.map(alert => `<p class="alert">${alert}</p>`).join('');
                    alertOutput.innerHTML = alertEntries;
                }
            }
        })
        .catch(err => {
            treatmentOutput.innerHTML = `<p>Error: Unable to fetch treatments. ${err.message}</p>`;
        });
    };

    // ✅ Move this after defining applyConditions
    applyButton.addEventListener("click", applyConditions);
});