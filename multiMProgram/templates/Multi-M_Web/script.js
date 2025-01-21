// Filename: script.js
// Creator: Robbie McCray

document.addEventListener("DOMContentLoaded", () => {
    const conditionDropdown = document.getElementById("condition-dropdown");
    const addConditionButton = document.getElementById("add-condition");
    const selectedConditionsContainer = document.getElementById("selected-conditions");
    const applyButton = document.getElementById("apply-button");
    const treatmentOutput = document.getElementById("treatment-output");
    const alertOutput = document.getElementById("alert-output");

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

        /*
        // Simulates fetching data from the backend (old)
        setTimeout(() => {
            treatmentOutput.innerHTML = `<p>Possible treatments for: ${selectedConditions.join(", ")}</p>`;
            
            // Display a simulated alert if there are conflicts
            if (selectedConditions.includes("Diabetes") && selectedConditions.includes("Asthma")) {
                alertOutput.innerHTML = "<p class='alert'>Warning: Drug conflict between Diabetes and Asthma treatments!</p>";
            }
        }, 1000);  // Simulate network delay
        */

        fetch('/suggest_treatment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ conditions: selectedConditions })
        })
        .then(response => response.json())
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

    // Event listener for apply button
    applyButton.addEventListener("click", applyConditions);
});