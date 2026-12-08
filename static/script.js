/*function onload() {
    const elements = document.querySelectorAll('.entry');

    elements.forEach(element => {
        element.addEventListener('click', (event) => {
            const old = document.getElementById("input-area")

            if (old != null) {
                old.remove()
            }

            const inputArea = document.createElement("form")
            inputArea.id = "input-area"
            inputArea.appendChild(document.createElement("input"))

            event.target.appendChild(inputArea)
        });
    });
}*/