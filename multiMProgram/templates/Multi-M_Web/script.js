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

    // Function to open tabs
    function openTab(evt, tabName) {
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
        document.getElementById(tabName).style.display = "block";
        evt.currentTarget.className += " active";
    }

    // Function to apply conditions and fetch suggestions
    const applyConditions = () => {
        treatmentOutput.innerHTML = "<p>Loading suggestions...</p>";
        alertOutput.innerHTML = "";
        fetch(`${BASE_URL}/suggest_treatment`, {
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
                treatmentOutput.innerHTML = `<p>Error: ${data.error}</p>`;
            } else {
                const treatmentEntries = Object.entries(data.treatments)
                    .map(([condition, treatment]) => `<li>${condition}: ${treatment}</li>`)
                    .join('');
                treatmentOutput.innerHTML = `<ul>${treatmentEntries}</ul>`;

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
    applyButton.addEventListener("click", applyConditions);
    // Open the default tab on page load
    document.getElementById("defaultOpen").click();
});