<h1>What is this tool?</h1>

<ul>
    <li>It mimicks Burpsuite Pro collaborator</li>
    <li>It listens for web and dns requests</li>
    <li>It shows these requests in a web ui</li>
    <li>It should be used to test for SSRF vulnerability</li>
</ul>

<h1><u>How to use this tool</u></h1>

<ul>
    <li>Be sure you are using minimum python 3.12.x</li>
    <li>Create your own venv: python -m venv venv</li>
    <li>Use your new venv as source</li>
    <li>Install the required librairies: pip install -r requirements.txt</li>
    <li>Launch the application: python app.py</li>
    <li>Everytime you will start the application, you will get a new URL. Open the URL shown in the terminal.</li>
    <li>When you test your target, you'll need to change the URL for your IP/domain.</li>
</ul>
