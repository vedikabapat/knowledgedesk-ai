document.addEventListener("DOMContentLoaded", async () => {

    const documentId = new URLSearchParams(window.location.search)
        .get("document_id");

    const token = localStorage.getItem("access_token");

    const videoLoading = document.getElementById("videoLoading");
    const videoPlayer = document.getElementById("videoPlayer");
    const youtubePlayer = document.getElementById("youtubePlayer");

    if (!documentId || !token) {
        videoLoading.textContent = "Document ID or login token missing.";
        return;
    }

    try {

        // Get video information
        const response = await fetch(
            `/api/v1/documents/${documentId}/preview`,
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );

        if (!response.ok) {
            throw new Error("Unable to load video information.");
        }

        const document = await response.json();

        // YouTube video
        if (
            document.source_type === "video_url" ||
            document.source_type === "youtube"
        ) {

            const videoId = getYouTubeVideoId(document.source_url);

            if (!videoId) {
                throw new Error("Invalid YouTube URL.");
            }

            youtubePlayer.src =
                `https://www.youtube.com/embed/${videoId}`;

            youtubePlayer.style.display = "block";

            videoLoading.style.display = "none";

            return;
        }

        // Uploaded video
        if (document.source_type === "video") {

            const videoResponse = await fetch(
                `/api/v1/documents/${documentId}/download`,
                {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                }
            );

            if (!videoResponse.ok) {
                throw new Error("Unable to load video file.");
            }

            const videoBlob = await videoResponse.blob();

            const videoUrl = URL.createObjectURL(videoBlob);

            videoPlayer.src = videoUrl;
            videoPlayer.style.display = "block";

            videoLoading.style.display = "none";

            return;
        }

        throw new Error("Unsupported video source type.");

    } catch (error) {

        console.error("Video loading error:", error);

        videoLoading.textContent = error.message;

    }

});


function getYouTubeVideoId(url) {

    try {

        const parsedUrl = new URL(url);

        if (parsedUrl.hostname === "youtu.be") {
            return parsedUrl.pathname.substring(1);
        }

        if (
            parsedUrl.hostname === "youtube.com" ||
            parsedUrl.hostname.endsWith(".youtube.com")
        ) {
            return parsedUrl.searchParams.get("v");
        }

    } catch (error) {

        console.error("Invalid YouTube URL:", error);

    }

    return null;
}
