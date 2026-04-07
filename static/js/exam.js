// ===============================
// EXAM TIMER + SECURITY HANDLER
// ===============================

let totalSeconds = 0;
let timerInterval = null;

// Initialize exam
function startExam(durationMinutes) {
    totalSeconds = durationMinutes * 60;

    updateTimer();
    timerInterval = setInterval(updateTimer, 1000);

    preventRefresh();
    preventBackButton();
}

// ===============================
// TIMER FUNCTION
// ===============================

function updateTimer() {
    const timerElement = document.getElementById("timer");

    let minutes = Math.floor(totalSeconds / 60);
    let seconds = totalSeconds % 60;

    timerElement.textContent =
        String(minutes).padStart(2, '0') + ":" +
        String(seconds).padStart(2, '0');

    if (totalSeconds <= 0) {
        clearInterval(timerInterval);
        alert("Time is up! Exam will be submitted automatically.");
        document.getElementById("examForm").submit();
    }

    totalSeconds--;
}

// ===============================
// PREVENT PAGE REFRESH
// ===============================

function preventRefresh() {
    window.addEventListener("keydown", function (e) {
        if (
            e.key === "F5" ||
            (e.ctrlKey && e.key === "r") ||
            (e.ctrlKey && e.key === "R")
        ) {
            e.preventDefault();
            alert("Refreshing is not allowed during exam!");
        }
    });
}

// ===============================
// PREVENT BACK BUTTON
// ===============================

function preventBackButton() {
    history.pushState(null, null, location.href);
    window.onpopstate = function () {
        history.go(1);
        alert("Back navigation is disabled during exam!");
    };
}

// ===============================
// BEFORE UNLOAD WARNING
// ===============================

window.addEventListener("beforeunload", function (e) {
    e.preventDefault();
    e.returnValue = "";
});

// ===============================
// AUTO SAVE (OPTIONAL)
// ===============================

function autoSaveAnswers() {
    const formData = new FormData(document.getElementById("examForm"));

    fetch("/autosave", {
        method: "POST",
        body: formData
    });
}

// Auto save every 30 seconds
setInterval(autoSaveAnswers, 30000);