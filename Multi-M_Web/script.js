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

    // Function to apply conditions and fetch suggestions (simulated here)
    const applyConditions = () => {
        treatmentOutput.innerHTML = "<p>Loading suggestions...</p>";
        alertOutput.innerHTML = "";

        // Simulate fetching data from the backend
        setTimeout(() => {
            treatmentOutput.innerHTML = `<p>Possible treatments for: ${selectedConditions.join(", ")}</p>`;
            
            // Display a simulated alert if there are conflicts
            if (selectedConditions.includes("Diabetes") && selectedConditions.includes("Hypertension")) {
                alertOutput.innerHTML = "<p class='alert'>Warning: Drug conflict between Diabetes and Hypertension treatments!</p>";
            }
        }, 1000);  // Simulate network delay
    };

    // Event listener for apply button
    applyButton.addEventListener("click", applyConditions);
});