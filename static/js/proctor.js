// let warningCount = 0;

// function increaseWarning(reason) {
//     warningCount++;
//     document.getElementById("warnings").innerText = warningCount;

//     alert("Warning: " + reason);

//     fetch("/log_warning", {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ reason: reason })
//     });

//     if (warningCount >= 3) {
//         alert("Too many warnings! Exam will be submitted.");
//         document.getElementById("examForm").submit();
//     }
// }

// /* FULLSCREEN */
// document.addEventListener("DOMContentLoaded", function () {
//     document.documentElement.requestFullscreen();
// });

// /* TAB SWITCH */
// document.addEventListener("visibilitychange", function () {
//     if (document.visibilityState === "hidden") {
//         increaseWarning("Tab Switching Detected");
//     }
// });

// /* EXIT FULLSCREEN */
// document.addEventListener("fullscreenchange", () => {
//     if (!document.fullscreenElement) {
//         increaseWarning("Exited Fullscreen");
//     }
// });

// /* BLOCK RIGHT CLICK */
// document.addEventListener("contextmenu", e => e.preventDefault());

// /* BLOCK COPY / PASTE */
// document.addEventListener("copy", e => e.preventDefault());
// document.addEventListener("paste", e => e.preventDefault());

// /* FACE DETECTION */

// const video = document.getElementById("video");

// async function startVideo() {
//     try {
//         const stream = await navigator.mediaDevices.getUserMedia({ video: true });
//         video.srcObject = stream;
//     } catch (err) {
//         alert("Camera access denied!");
//         console.error(err);
//     }
// }

// async function loadModels() {
//     await faceapi.nets.tinyFaceDetector.loadFromUri("/static/models");
// }

// video.addEventListener("play", () => {
//     setInterval(async () => {
//         const detections = await faceapi.detectAllFaces(
//             video,
//             new faceapi.TinyFaceDetectorOptions()
//         );

//         if (detections.length === 0) {
//             increaseWarning("No Face Detected");
//         }

//         if (detections.length > 1) {
//             increaseWarning("Multiple Faces Detected");
//         }

//     }, 4000);
// });

// document.addEventListener("DOMContentLoaded", async function () {
//     await loadModels();
//     await startVideo();
// });




let warningCount = 0;

function increaseWarning(reason) {
    warningCount++;
    document.getElementById("warnings").innerText = warningCount;

    alert("Warning: " + reason);

    fetch("/log_warning", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reason: reason })
    });

    if (warningCount >= 3) {
        alert("Too many warnings! Exam will be submitted.");
        document.getElementById("examForm").submit();
    }
}

/* FULLSCREEN */
document.addEventListener("DOMContentLoaded", function () {
    document.documentElement.requestFullscreen();
});

/* TAB SWITCH */
document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") {
        increaseWarning("Tab Switching Detected");
    }
});

/* EXIT FULLSCREEN */
document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement) {
        increaseWarning("Exited Fullscreen");
    }
});

/* BLOCK RIGHT CLICK */
document.addEventListener("contextmenu", e => e.preventDefault());

/* BLOCK COPY / PASTE */
document.addEventListener("copy", e => e.preventDefault());
document.addEventListener("paste", e => e.preventDefault());

/* ========================= */
/* FACE DETECTION + CAMERA   */
/* ========================= */

document.addEventListener("DOMContentLoaded", async function () {

    const video = document.getElementById("video");

    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        console.log("Camera started successfully");
    } catch (err) {
        console.error("Camera error:", err);
        alert("Camera error: " + err.message);
    }

// Detect window resize (Split screen / side by side)
window.addEventListener("resize", function () {
    if (window.innerWidth < screen.width * 0.9) {
        increaseWarning("Split screen detected");
    }
});


// let fullScreenWidth = screen.width;
// let fullScreenHeight = screen.height;

// function checkSplitScreen() {

//     const widthDifference = fullScreenWidth - window.innerWidth;
//     const heightDifference = fullScreenHeight - window.innerHeight;

//     if (widthDifference > 100 || heightDifference > 100) {
//         increaseWarning("Split screen or resized window detected");
//     }
// }

// window.addEventListener("resize", checkSplitScreen);


let initialWidth;
let initialHeight;

document.addEventListener("DOMContentLoaded", function () {

    // Request fullscreen first
    document.documentElement.requestFullscreen();

    // Wait a little and store actual fullscreen size
    setTimeout(() => {
        initialWidth = window.innerWidth;
        initialHeight = window.innerHeight;
        console.log("Initial fullscreen size saved");
    }, 1000);

});

    async function loadModels() {
        await faceapi.nets.tinyFaceDetector.loadFromUri("/static/models");
    }

    await loadModels();
    await startVideo();

    video.addEventListener("play", () => {
        setInterval(async () => {
            const detections = await faceapi.detectAllFaces(
                video,
                new faceapi.TinyFaceDetectorOptions()
            );

            if (detections.length === 0) {
                increaseWarning("No Face Detected");
            }

            if (detections.length > 1) {
                increaseWarning("Multiple Faces Detected");
            }

        }, 4000);
    });

});