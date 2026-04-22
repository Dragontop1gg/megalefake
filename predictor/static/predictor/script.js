const fillButton = document.getElementById("fill-fake");
const clearButton = document.getElementById("clear-form");
const form = document.getElementById("predict-form");
const cityPreset = document.getElementById("city-preset");
const fakeDataNode = document.getElementById("fake-city-data");

if (fillButton && form && cityPreset && fakeDataNode) {
    const fakeCityData = JSON.parse(fakeDataNode.textContent);
    const fillFromSelectedCity = () => {
        const inputs = form.querySelectorAll('input[type="number"]');
        const cityKey = cityPreset.value;
        const cityRows = fakeCityData[cityKey] || [];
        const picked = cityRows[Math.floor(Math.random() * cityRows.length)] || [];

        inputs.forEach((input, index) => {
            const value = picked[index];
            input.value = Number.isFinite(value) ? value : "";
        });
    };

    fillButton.addEventListener("click", fillFromSelectedCity);
    cityPreset.addEventListener("change", fillFromSelectedCity);
}

if (clearButton && form && cityPreset) {
    clearButton.addEventListener("click", () => {
        const inputs = form.querySelectorAll('input[type="number"]');
        inputs.forEach((input) => {
            input.value = "";
        });
        cityPreset.selectedIndex = 0;
    });
}
