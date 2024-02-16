document.addEventListener("DOMContentLoaded", function() {
    console.log('in event listener');
    const overlay = document.getElementById('overlay');
    const spinner = document.getElementById('spinner');

    function showOverlay() {
        overlay.style.display = 'flex';
    }

    function hideOverlay() {
        overlay.style.display = 'none';
    }

    function showSpinner() {
        showOverlay();
        spinner.style.display = 'block';
    }

    function hideSpinner() {
        hideOverlay();
        spinner.style.display = 'none';
    }

    document.getElementById("myForm").addEventListener("submit", function(event) {
        showSpinner();
        event.preventDefault();
        const userInput = document.getElementById("userInput").value;

        const url = new URL('/process_data/', window.location.origin);
        url.searchParams.append('content_url', userInput);
        fetch(url, {method: 'GET'})
            .then(response => {
                const responseJson = response.json();
                return responseJson.then(response => {
                    if (response.error) {
                        throw new Error(response.error);
                    } else {
                        return responseJson;
                    }
                });
            })
            .then(data => {
                // Process the data and update the frontend
                const negativeDiv = document.getElementById("negativeDiv");
                const neutralDiv = document.getElementById("neutralDiv");
                const positiveDiv = document.getElementById("positiveDiv");

                const negativeList = data[0];
                const neutralList = data[1];
                const positiveList = data[2];

                const procentOfNegative = data['percentages'][0] || 0;
                const procentOfNeutral = data['percentages'][1] || 0;
                const procentOfPositive = data['percentages'][2] || 0;

                // Join the selected list values into a string for displaying
                const negativeJoinedValues = negativeList?.join("<br><br>");
                const neutralJoinedValues = neutralList?.join("<br><br>");
                const positiveJoinedValues = positiveList?.join("<br><br>");

                // Update the content of the <div> with the joined values
                negativeDiv.innerHTML = negativeJoinedValues || '';
                neutralDiv.innerHTML = neutralJoinedValues || '';
                positiveDiv.innerHTML = positiveJoinedValues || '';
                document.getElementById("negative_title").innerHTML = "negative &#x1F922 (" + procentOfNegative + "%)";
                document.getElementById("neutral_title").innerHTML = "neutral &#x1F610 (" + procentOfNeutral + "%)";
                document.getElementById("positive_title").innerHTML = "positive &#x1F604 (" + procentOfPositive + "%)";

                document.getElementById("userInput").value = "";
                hideSpinner();
            })
            .catch(error => {
                hideSpinner();
                const errorContainer = document.getElementById('errorContainer');
                const errorMessageElement = document.getElementById('errorMessage');
                errorMessageElement.textContent = error.message;
                document.getElementById("errorContainer").style.display = "inline";
                setTimeout(() => {
                    document.getElementById("errorContainer").style.display = "none";
                }, 3500);
            });
    });
});
(function(w,d,s,l,i) {
    w[l] = w[l]||[];
    w[l].push({
        'gtm.start': new Date().getTime(),
        event:'gtm.js'
    });
    var f = d.getElementsByTagName(s)[0],
    j = d.createElement(s),
    dl = l!='dataLayer' ? '&l='+l : '';
    j.async = true;
    j.src = 'https://www.googletagmanager.com/gtm.js?id=' + i + dl;
    f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-PGW9GLRQ');